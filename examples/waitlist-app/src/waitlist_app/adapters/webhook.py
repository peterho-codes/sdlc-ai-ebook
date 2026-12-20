"""Signed outbound webhook notification adapter with SSRF validation (UC-6, NFR-5..NFR-8)."""

from __future__ import annotations

import hashlib
import hmac
import ipaddress
import json
import logging
import socket
import urllib.error
import urllib.request
from collections.abc import Callable
from datetime import UTC
from urllib.parse import urlparse

from waitlist_app.ports.notifications import NotificationEvent

logger = logging.getLogger(__name__)

WebhookTransport = Callable[[str, bytes, dict[str, str], float], int]
IPAddress = ipaddress.IPv4Address | ipaddress.IPv6Address


def _is_disallowed_ip(ip: IPAddress) -> bool:
    """Return True if an IP address belongs to any non-public or special range (NFR-5)."""
    if (
        isinstance(ip, ipaddress.IPv6Address)
        and ip.ipv4_mapped is not None
        and _is_disallowed_ip(ip.ipv4_mapped)
    ):
        return True
    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def validate_webhook_url(url: str, *, allow_private_urls: bool = False) -> None:
    """Validate a webhook destination URL against SSRF rules (NFR-5).

    Raises ValueError if the URL fails validation.
    """
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    allowed_schemes = {"https", "http"} if allow_private_urls else {"https"}
    if scheme not in allowed_schemes:
        expected = "http or https" if allow_private_urls else "https"
        raise ValueError(f"Webhook URL scheme must be {expected}.")

    if not parsed.hostname:
        raise ValueError("Webhook URL must include a hostname.")

    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Webhook URL must not contain embedded credentials.")

    if allow_private_urls:
        return

    hostname = parsed.hostname
    if hostname.lower() == "localhost" or hostname.lower().endswith(".localhost"):
        raise ValueError("Webhook URL must not target localhost.")

    try:
        literal_ip = ipaddress.ip_address(hostname)
    except ValueError:
        literal_ip = None

    if literal_ip is not None:
        if _is_disallowed_ip(literal_ip):
            raise ValueError("Webhook URL must not target a non-public IP address.")
        return

    port = parsed.port or 443
    try:
        addr_infos = socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise ValueError(
            f"Webhook URL hostname could not be resolved ({exc.__class__.__name__})."
        ) from exc

    if not addr_infos:
        raise ValueError("Webhook URL hostname did not resolve to any IP address.")

    for info in addr_infos:
        raw_ip = info[4][0]
        if not isinstance(raw_ip, str):
            raise ValueError("Webhook URL resolved to an invalid address format.")
        clean_ip = raw_ip.split("%", 1)[0]
        try:
            resolved_ip = ipaddress.ip_address(clean_ip)
        except ValueError as exc:
            raise ValueError("Webhook URL resolved to an unparseable IP address.") from exc
        if _is_disallowed_ip(resolved_ip):
            raise ValueError("Webhook URL resolves to a non-public IP address.")


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Disable automatic HTTP redirects to prevent redirect-based SSRF bypasses (NFR-5)."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: object,
        code: int,
        msg: str,
        headers: object,
        newurl: str,
    ) -> urllib.request.Request | None:
        return None


_NO_REDIRECT_OPENER = urllib.request.build_opener(_NoRedirectHandler())


def _default_transport(url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
    """Dispatch an HTTP POST using only the Python 3.12 stdlib, without following redirects."""
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with _NO_REDIRECT_OPENER.open(request, timeout=timeout) as response:
            return int(response.status)
    except urllib.error.HTTPError as exc:
        return int(exc.code)


# ANCHOR: webhook_adapter
class WebhookNotificationAdapter:
    """Outbound HTTPS webhook adapter with SSRF checks, HMAC signing, and fail-open delivery."""

    def __init__(
        self,
        url: str,
        secret: str = "",
        timeout_seconds: float = 3.0,
        *,
        allow_private_urls: bool = False,
        transport: WebhookTransport | None = None,
    ) -> None:
        if timeout_seconds <= 0:
            raise ValueError("Webhook timeout_seconds must be greater than zero.")
        validate_webhook_url(url, allow_private_urls=allow_private_urls)
        self._url = url
        self._secret = secret
        self._timeout_seconds = timeout_seconds
        self._allow_private_urls = allow_private_urls
        self._transport: WebhookTransport = transport or _default_transport

    def _build_payload(self, event: NotificationEvent) -> bytes:
        occurred_at = event.occurred_at
        if occurred_at.tzinfo is None:
            occurred_at = occurred_at.replace(tzinfo=UTC)
        payload = {
            "event_type": event.event_type.value,
            "event_id": event.event_id,
            "registration_id": event.registration_id,
            "recipient_email": event.recipient_email,
            "occurred_at": occurred_at.astimezone(UTC).isoformat(),
        }
        return json.dumps(payload, separators=(",", ":")).encode("utf-8")

    def _build_headers(self, body: bytes) -> dict[str, str]:
        headers: dict[str, str] = {"Content-Type": "application/json"}
        if self._secret:
            digest = hmac.new(
                self._secret.encode("utf-8"),
                body,
                hashlib.sha256,
            ).hexdigest()
            headers["X-Waitlist-Signature"] = f"sha256={digest}"
        return headers

    def send(self, event: NotificationEvent) -> None:
        try:
            validate_webhook_url(self._url, allow_private_urls=self._allow_private_urls)
        except ValueError as exc:
            logger.warning(
                "webhook blocked by SSRF check event_type=%s event_id=%s reason=%s",
                event.event_type.value,
                event.event_id,
                exc,
            )
            return

        body = self._build_payload(event)
        headers = self._build_headers(body)

        try:
            status = self._transport(self._url, body, headers, self._timeout_seconds)
        except (OSError, RuntimeError) as exc:
            logger.warning(
                "webhook delivery failed event_type=%s event_id=%s error_type=%s",
                event.event_type.value,
                event.event_id,
                exc.__class__.__name__,
            )
            return

        if status < 200 or status >= 300:
            logger.warning(
                "webhook delivery returned non-2xx status=%s event_type=%s event_id=%s",
                status,
                event.event_type.value,
                event.event_id,
            )
            return

        logger.info(
            "webhook delivered status=%s event_type=%s event_id=%s",
            status,
            event.event_type.value,
            event.event_id,
        )
# ANCHOR_END: webhook_adapter
