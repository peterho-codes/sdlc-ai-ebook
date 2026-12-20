"""Tests for UC-5 (VIP priority promotion), UC-6 (signed webhooks), and NFR-5..NFR-8."""

from __future__ import annotations

import hashlib
import hmac
import io
import json
import logging
import socket
import urllib.error
import urllib.request
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from waitlist_app.adapters.memory_repo import InMemoryEventRepository
from waitlist_app.adapters.notifications import (
    AdapterNotificationObserver,
    ConsoleNotificationAdapter,
    InMemoryNotificationSpy,
)
from waitlist_app.adapters.webhook import (
    WebhookNotificationAdapter,
    _default_transport,
    validate_webhook_url,
)
from waitlist_app.domain.models import AttendeeTier, EventStatus, Registration, RegistrationStatus
from waitlist_app.domain.strategies import FifoPromotionStrategy, VipPriorityPromotionStrategy
from waitlist_app.factory import (
    create_observers,
    create_promotion_strategy,
    create_waitlist_service,
)
from waitlist_app.ports.notifications import NotificationEvent, NotificationEventType
from waitlist_app.services.waitlist_service import WaitlistService

PUBLIC_IP = "93.184.216.34"


def _make_addrinfo(ip: str, family: int = socket.AF_INET) -> list[tuple[Any, ...]]:
    sockaddr: tuple[Any, ...] = (ip, 443) if family == socket.AF_INET else (ip, 443, 0, 0)
    return [(family, socket.SOCK_STREAM, 6, "", sockaddr)]


def _mock_public_dns(monkeypatch: pytest.MonkeyPatch, ip: str = PUBLIC_IP) -> None:
    def fake_getaddrinfo(
        host: str, port: int, family: int = 0, type: int = 0, proto: int = 0, flags: int = 0
    ) -> list[tuple[Any, ...]]:
        del host, port, family, type, proto, flags
        addr_family = socket.AF_INET6 if ":" in ip else socket.AF_INET
        return _make_addrinfo(ip, addr_family)

    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)


def _make_registration(
    reg_id: str,
    tier: AttendeeTier = AttendeeTier.STANDARD,
    seq: int | None = None,
    created_at: datetime | None = None,
) -> Registration:
    return Registration(
        id=reg_id,
        event_id="evt-1",
        attendee_name=f"Attendee {reg_id}",
        email=f"{reg_id}@example.com",
        status=RegistrationStatus.WAITLISTED,
        tier=tier,
        seq=seq,
        created_at=created_at or datetime(2026, 12, 20, 10, 0, tzinfo=UTC),
    )


def _sample_event(occurred_at: datetime | None = None) -> NotificationEvent:
    return NotificationEvent(
        event_type=NotificationEventType.REGISTRATION_PROMOTED,
        event_id="evt-123",
        registration_id="reg-456",
        recipient_email="vip@example.com",
        occurred_at=occurred_at or datetime(2026, 12, 20, 12, 30, 45, tzinfo=UTC),
    )


# ---------------------------------------------------------------------------
# UC-5: VIP Priority Waitlist Promotion
# ---------------------------------------------------------------------------


def test_vip_strategy_returns_none_for_empty_waitlist() -> None:
    assert VipPriorityPromotionStrategy().select_next([]) is None


def test_vip_strategy_prioritises_vip_over_earlier_standard() -> None:
    t0 = datetime(2026, 12, 20, 10, 0, tzinfo=UTC)
    std_early = _make_registration("std-1", AttendeeTier.STANDARD, seq=1, created_at=t0)
    vip_later = _make_registration(
        "vip-1", AttendeeTier.VIP, seq=5, created_at=t0 + timedelta(minutes=5)
    )
    vip_latest = _make_registration(
        "vip-2", AttendeeTier.VIP, seq=6, created_at=t0 + timedelta(minutes=10)
    )

    chosen = VipPriorityPromotionStrategy().select_next([std_early, vip_latest, vip_later])
    assert chosen is not None
    assert chosen.id == "vip-1"


def test_vip_strategy_tie_breakers_by_seq_created_at_then_id() -> None:
    t0 = datetime(2026, 12, 20, 10, 0, tzinfo=UTC)
    t1 = t0 + timedelta(seconds=10)

    # seq beats earlier created_at
    vip_seq_2 = _make_registration("a", AttendeeTier.VIP, seq=2, created_at=t0)
    vip_seq_1 = _make_registration("z", AttendeeTier.VIP, seq=1, created_at=t1)
    assert VipPriorityPromotionStrategy().select_next([vip_seq_2, vip_seq_1]) == vip_seq_1

    # same seq (None) breaks ties by created_at
    vip_older = _make_registration("b", AttendeeTier.VIP, seq=None, created_at=t0)
    vip_newer = _make_registration("a", AttendeeTier.VIP, seq=None, created_at=t1)
    assert VipPriorityPromotionStrategy().select_next([vip_newer, vip_older]) == vip_older

    # same seq and created_at breaks ties by id
    vip_id_a = _make_registration("a", AttendeeTier.VIP, seq=3, created_at=t0)
    vip_id_b = _make_registration("b", AttendeeTier.VIP, seq=3, created_at=t0)
    assert VipPriorityPromotionStrategy().select_next([vip_id_b, vip_id_a]) == vip_id_a


def test_vip_strategy_falls_back_to_earliest_standard() -> None:
    t0 = datetime(2026, 12, 20, 10, 0, tzinfo=UTC)
    std_1 = _make_registration("std-1", AttendeeTier.STANDARD, seq=1, created_at=t0)
    std_2 = _make_registration(
        "std-2", AttendeeTier.STANDARD, seq=2, created_at=t0 + timedelta(minutes=1)
    )

    chosen = VipPriorityPromotionStrategy().select_next([std_2, std_1])
    assert chosen is not None
    assert chosen.id == "std-1"


def test_waitlist_service_promotes_vip_first_without_modifying_service() -> None:
    spy = InMemoryNotificationSpy()
    svc = WaitlistService(
        repository=InMemoryEventRepository(),
        promotion_strategy=VipPriorityPromotionStrategy(),
        observers=[spy],
    )
    event = svc.open_event(svc.create_event("Summit", capacity=1).id)
    confirmed, _ = svc.register(event.id, "First", "first@example.com")
    std_wait, _ = svc.register(event.id, "Standard", "std@example.com", tier=AttendeeTier.STANDARD)
    vip_wait, _ = svc.register(event.id, "VIP", "vip@example.com", tier=AttendeeTier.VIP)
    assert confirmed.status == RegistrationStatus.CONFIRMED
    assert std_wait.status == RegistrationStatus.WAITLISTED
    assert vip_wait.status == RegistrationStatus.WAITLISTED

    svc.cancel_registration(event.id, confirmed.id)
    promoted_events = [
        e for e in spy.events if e.event_type == NotificationEventType.REGISTRATION_PROMOTED
    ]
    assert len(promoted_events) == 1
    assert promoted_events[0].registration_id == vip_wait.id

    svc.cancel_registration(event.id, vip_wait.id)
    promoted_events = [
        e for e in spy.events if e.event_type == NotificationEventType.REGISTRATION_PROMOTED
    ]
    assert len(promoted_events) == 2
    assert promoted_events[1].registration_id == std_wait.id
    assert svc.get_event(event.id).status == EventStatus.FULL


def test_factory_promotion_strategy_selection(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PROMOTION_STRATEGY", raising=False)
    assert isinstance(create_promotion_strategy(), FifoPromotionStrategy)

    monkeypatch.setenv("PROMOTION_STRATEGY", "fifo")
    assert isinstance(create_promotion_strategy(), FifoPromotionStrategy)

    monkeypatch.setenv("PROMOTION_STRATEGY", "  VIP  ")
    assert isinstance(create_promotion_strategy(), VipPriorityPromotionStrategy)

    monkeypatch.setenv("PROMOTION_STRATEGY", "lifo")
    with pytest.raises(ValueError, match=r"fifo.*vip"):
        create_promotion_strategy()


# ---------------------------------------------------------------------------
# UC-6 & Factory wiring
# ---------------------------------------------------------------------------


def test_webhook_payload_and_transport_arguments(monkeypatch: pytest.MonkeyPatch) -> None:
    _mock_public_dns(monkeypatch)
    captured: list[tuple[str, bytes, dict[str, str], float]] = []

    def transport(url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        captured.append((url, body, headers, timeout))
        return 202

    adapter = WebhookNotificationAdapter(
        url="https://hooks.example.com/waitlist",
        timeout_seconds=4.5,
        transport=transport,
    )
    event = _sample_event()
    adapter.send(event)

    assert len(captured) == 1
    url, body, headers, timeout = captured[0]
    assert url == "https://hooks.example.com/waitlist"
    assert timeout == 4.5
    assert headers["Content-Type"] == "application/json"

    decoded = json.loads(body.decode("utf-8"))
    assert decoded == {
        "event_type": "REGISTRATION_PROMOTED",
        "event_id": "evt-123",
        "registration_id": "reg-456",
        "recipient_email": "vip@example.com",
        "occurred_at": "2026-12-20T12:30:45+00:00",
    }


def test_webhook_normalises_naive_datetime_to_utc(monkeypatch: pytest.MonkeyPatch) -> None:
    _mock_public_dns(monkeypatch)
    seen_body: list[bytes] = []

    def transport(url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        del url, headers, timeout
        seen_body.append(body)
        return 200

    adapter = WebhookNotificationAdapter(
        url="https://hooks.example.com/waitlist",
        transport=transport,
    )
    adapter.send(_sample_event(occurred_at=datetime(2026, 12, 20, 12, 30, 45)))

    decoded = json.loads(seen_body[0].decode("utf-8"))
    assert decoded["occurred_at"] == "2026-12-20T12:30:45+00:00"


def test_factory_observers_wiring(monkeypatch: pytest.MonkeyPatch) -> None:
    _mock_public_dns(monkeypatch)
    monkeypatch.setenv("STORAGE_BACKEND", "memory")
    monkeypatch.delenv("WEBHOOK_URL", raising=False)
    monkeypatch.delenv("WEBHOOK_SECRET", raising=False)
    monkeypatch.delenv("WEBHOOK_TIMEOUT_SECONDS", raising=False)

    observers = create_observers()
    assert len(observers) == 1
    assert isinstance(observers[0], AdapterNotificationObserver)
    assert isinstance(observers[0]._adapter, ConsoleNotificationAdapter)

    monkeypatch.setenv("WEBHOOK_URL", "   ")
    assert len(create_observers()) == 1

    monkeypatch.setenv("WEBHOOK_URL", "https://hooks.example.com/events")
    monkeypatch.setenv("WEBHOOK_SECRET", "top-secret-key")
    monkeypatch.setenv("WEBHOOK_TIMEOUT_SECONDS", "5.5")

    observers_with_webhook = create_observers()
    assert len(observers_with_webhook) == 2
    assert isinstance(observers_with_webhook[0]._adapter, ConsoleNotificationAdapter)  # type: ignore[attr-defined]
    webhook = observers_with_webhook[1]._adapter  # type: ignore[attr-defined]
    assert isinstance(webhook, WebhookNotificationAdapter)
    assert webhook._url == "https://hooks.example.com/events"
    assert webhook._secret == "top-secret-key"
    assert webhook._timeout_seconds == 5.5

    # Default timeout is 3.0s
    monkeypatch.delenv("WEBHOOK_TIMEOUT_SECONDS", raising=False)
    default_timeout_webhook = create_observers()[1]._adapter  # type: ignore[attr-defined]
    assert isinstance(default_timeout_webhook, WebhookNotificationAdapter)
    assert default_timeout_webhook._timeout_seconds == 3.0

    # End-to-end service factory smoke check with VIP strategy + webhook
    monkeypatch.setenv("PROMOTION_STRATEGY", "vip")
    svc = create_waitlist_service()
    assert isinstance(svc._strategy, VipPriorityPromotionStrategy)
    assert len(svc._observers) == 2


def test_default_transport_posts_and_handles_http_error(monkeypatch: pytest.MonkeyPatch) -> None:
    captured_req: list[urllib.request.Request] = []
    captured_timeout: list[float] = []

    class FakeResponse:
        status = 204

        def __enter__(self) -> FakeResponse:
            return self

        def __exit__(self, *args: object) -> None:
            return None

    def fake_urlopen(req: urllib.request.Request, timeout: float = 0) -> FakeResponse:
        captured_req.append(req)
        captured_timeout.append(timeout)
        return FakeResponse()

    monkeypatch.setattr(
        "waitlist_app.adapters.webhook._NO_REDIRECT_OPENER.open", fake_urlopen
    )
    status = _default_transport(
        "https://hooks.example.com/in", b'{"ok":true}', {"Content-Type": "application/json"}, 2.5
    )
    assert status == 204
    assert captured_req[0].get_method() == "POST"
    assert captured_req[0].data == b'{"ok":true}'
    assert captured_timeout[0] == 2.5

    def fake_http_error(req: urllib.request.Request, timeout: float = 0) -> FakeResponse:
        del req, timeout
        raise urllib.error.HTTPError(
            "https://hooks.example.com/in", 502, "Bad Gateway", None, io.BytesIO(b"")  # type: ignore[arg-type]
        )

    monkeypatch.setattr(
        "waitlist_app.adapters.webhook._NO_REDIRECT_OPENER.open", fake_http_error
    )
    assert _default_transport("https://hooks.example.com/in", b"{}", {}, 1.0) == 502


def test_no_redirect_handler_blocks_ssrf_redirects() -> None:
    from waitlist_app.adapters.webhook import _NoRedirectHandler

    handler = _NoRedirectHandler()
    req = urllib.request.Request("https://hooks.example.com/in", method="POST")
    result = handler.redirect_request(
        req, None, 302, "Found", {}, "http://169.254.169.254/latest/meta-data/"
    )
    assert result is None


# ---------------------------------------------------------------------------
# NFR-5: SSRF Defence
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "bad_url",
    [
        "http://hooks.example.com/event",
        "ftp://hooks.example.com/event",
        "https:///missing-host",
        "https://",
        "https://user:pass@hooks.example.com/event",
        "https://user@hooks.example.com/event",
        "https://localhost/event",
        "https://sub.localhost/event",
        "https://127.0.0.1/event",
        "https://[::1]/event",
        "https://10.0.0.1/event",
        "https://172.16.0.1/event",
        "https://192.168.1.1/event",
        "https://169.254.169.254/latest/meta-data/",
        "https://0.0.0.0/event",
        "https://224.0.0.1/event",
        "https://240.0.0.1/event",
        "https://[::ffff:127.0.0.1]/event",
    ],
)
def test_ssrf_rejects_disallowed_urls_at_init(bad_url: str) -> None:
    with pytest.raises(ValueError):
        WebhookNotificationAdapter(url=bad_url)


def test_ssrf_rejects_non_public_dns_resolution(monkeypatch: pytest.MonkeyPatch) -> None:
    # Single private IP
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: _make_addrinfo("10.20.30.40"),
    )
    with pytest.raises(ValueError):
        validate_webhook_url("https://internal.example.com/hook")

    # Mixed public + link-local metadata IP must still be rejected
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: (
            _make_addrinfo(PUBLIC_IP) + _make_addrinfo("169.254.169.254")
        ),
    )
    with pytest.raises(ValueError):
        validate_webhook_url("https://dual.example.com/hook")

    # DNS failure fails closed
    def failing_dns(*args: object, **kwargs: object) -> list[tuple[Any, ...]]:
        raise socket.gaierror("name resolution failed")

    monkeypatch.setattr(socket, "getaddrinfo", failing_dns)
    with pytest.raises(ValueError):
        validate_webhook_url("https://unresolvable.example.com/hook")


def test_ssrf_allows_public_ip_and_explicit_private_opt_in(monkeypatch: pytest.MonkeyPatch) -> None:
    # Literal public IP does not need DNS
    validate_webhook_url(f"https://{PUBLIC_IP}/hook")

    # Hostname resolving to public IP passes
    _mock_public_dns(monkeypatch, PUBLIC_IP)
    validate_webhook_url("https://hooks.example.com/hook")

    # Explicit opt-in permits http and loopback for local testing
    validate_webhook_url("http://localhost:8080/hook", allow_private_urls=True)
    validate_webhook_url("http://127.0.0.1:8080/hook", allow_private_urls=True)

    # Embedded credentials remain rejected even when allow_private_urls=True
    with pytest.raises(ValueError):
        validate_webhook_url("http://admin:pw@localhost:8080/hook", allow_private_urls=True)


def test_ssrf_revalidates_before_sending_and_fails_open(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    current_ip = {"value": PUBLIC_IP}

    def dynamic_dns(*args: object, **kwargs: object) -> list[tuple[Any, ...]]:
        return _make_addrinfo(current_ip["value"])

    monkeypatch.setattr(socket, "getaddrinfo", dynamic_dns)
    calls = 0

    def transport(url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        nonlocal calls
        del url, body, headers, timeout
        calls += 1
        return 200

    adapter = WebhookNotificationAdapter(
        url="https://rebinding.example.com/hook",
        secret="never-leak-this-secret",
        transport=transport,
    )

    # Simulate DNS rebinding to cloud metadata IP between init and send
    current_ip["value"] = "169.254.169.254"
    with caplog.at_level(logging.WARNING):
        adapter.send(_sample_event())

    assert calls == 0
    assert any("SSRF" in rec.message for rec in caplog.records)
    assert "never-leak-this-secret" not in caplog.text


def test_webhook_rejects_non_positive_timeout() -> None:
    with pytest.raises(ValueError):
        WebhookNotificationAdapter(url=f"https://{PUBLIC_IP}/hook", timeout_seconds=0)
    with pytest.raises(ValueError):
        WebhookNotificationAdapter(url=f"https://{PUBLIC_IP}/hook", timeout_seconds=-1.0)


# ---------------------------------------------------------------------------
# NFR-6: Integrity / HMAC-SHA256 Signing
# ---------------------------------------------------------------------------


def test_webhook_signs_exact_body_bytes_with_hmac_sha256(monkeypatch: pytest.MonkeyPatch) -> None:
    _mock_public_dns(monkeypatch)
    captured: list[tuple[bytes, dict[str, str]]] = []

    def transport(url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        del url, timeout
        captured.append((body, headers))
        return 200

    secret = "whsec_super_secret_value"
    adapter = WebhookNotificationAdapter(
        url="https://hooks.example.com/signed",
        secret=secret,
        transport=transport,
    )
    adapter.send(_sample_event())

    body, headers = captured[0]
    expected = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    assert headers["X-Waitlist-Signature"] == f"sha256={expected}"


def test_webhook_omits_signature_header_when_secret_is_empty(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _mock_public_dns(monkeypatch)
    captured_headers: list[dict[str, str]] = []

    def transport(url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        del url, body, timeout
        captured_headers.append(headers)
        return 200

    adapter = WebhookNotificationAdapter(
        url="https://hooks.example.com/unsigned",
        secret="",
        transport=transport,
    )
    adapter.send(_sample_event())

    assert "X-Waitlist-Signature" not in captured_headers[0]


# ---------------------------------------------------------------------------
# NFR-7: Fault Isolation & NFR-8: Secret Hygiene
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "exc",
    [
        OSError("connection reset"),
        TimeoutError("timed out"),
        urllib.error.URLError("dns error"),
        RuntimeError("unexpected failure"),
    ],
)
def test_webhook_isolates_transport_exceptions(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, exc: Exception
) -> None:
    _mock_public_dns(monkeypatch)

    def failing_transport(url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        del url, body, headers, timeout
        raise exc

    adapter = WebhookNotificationAdapter(
        url="https://hooks.example.com/fail",
        secret="my-ultra-secret-token",
        transport=failing_transport,
    )
    with caplog.at_level(logging.WARNING):
        adapter.send(_sample_event())

    assert any("webhook delivery failed" in rec.message for rec in caplog.records)
    assert "my-ultra-secret-token" not in caplog.text


@pytest.mark.parametrize("bad_status", [199, 302, 400, 404, 500, 503])
def test_webhook_logs_non_2xx_without_raising(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, bad_status: int
) -> None:
    _mock_public_dns(monkeypatch)
    adapter = WebhookNotificationAdapter(
        url="https://hooks.example.com/bad-status",
        secret="another-secret-token",
        transport=lambda url, body, headers, timeout: bad_status,
    )
    with caplog.at_level(logging.WARNING):
        adapter.send(_sample_event())

    assert any(str(bad_status) in rec.message for rec in caplog.records)
    assert "another-secret-token" not in caplog.text


def test_secret_never_appears_in_logs_or_repr(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    _mock_public_dns(monkeypatch)
    secret = "whsec_do_not_ever_log_me_12345"

    # Success path
    ok_adapter = WebhookNotificationAdapter(
        url="https://hooks.example.com/ok",
        secret=secret,
        transport=lambda url, body, headers, timeout: 200,
    )
    assert secret not in repr(ok_adapter)
    with caplog.at_level(logging.DEBUG):
        ok_adapter.send(_sample_event())
    assert secret not in caplog.text

    # Failure path where exception text itself tries to leak the secret
    caplog.clear()

    def leaky_transport(url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        del url, body, headers, timeout
        raise RuntimeError(f"transport exploded with {secret}")

    fail_adapter = WebhookNotificationAdapter(
        url="https://hooks.example.com/leaky",
        secret=secret,
        transport=leaky_transport,
    )
    with caplog.at_level(logging.DEBUG):
        fail_adapter.send(_sample_event())
    assert secret not in caplog.text


def test_waitlist_service_succeeds_when_webhook_fails_or_times_out(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _mock_public_dns(monkeypatch)

    def flaky_transport(url: str, body: bytes, headers: dict[str, str], timeout: float) -> int:
        del url, body, headers, timeout
        raise TimeoutError("downstream timeout")

    webhook = WebhookNotificationAdapter(
        url="https://hooks.example.com/flaky",
        secret="service-secret",
        transport=flaky_transport,
    )
    svc = WaitlistService(
        repository=InMemoryEventRepository(),
        promotion_strategy=VipPriorityPromotionStrategy(),
        observers=[AdapterNotificationObserver(webhook)],
    )

    event = svc.open_event(svc.create_event("Fault Tolerance", capacity=1).id)
    r1, _ = svc.register(event.id, "Alice", "alice@example.com")
    r2, _ = svc.register(event.id, "Bob", "bob@example.com", tier=AttendeeTier.VIP)
    assert r1.status == RegistrationStatus.CONFIRMED
    assert r2.status == RegistrationStatus.WAITLISTED

    cancelled = svc.cancel_registration(event.id, r1.id)
    assert cancelled.status == RegistrationStatus.CANCELLED
    assert svc.get_event(event.id).status == EventStatus.FULL
