# ADR 0003 — Webhook Delivery, Signing, and SSRF Boundaries

- **Status:** Accepted
- **Date:** 2026-12-20
- **Milestone:** `ch09`

## Context

Organisers want real-time outbound notifications when seats are confirmed, waitlisted, promoted, or cancelled. Adding an HTTP webhook integration inside a serverless API introduces three operational and security risks:

1. **SSRF exposure:** accepting an arbitrary destination URL can allow requests to internal services or cloud metadata endpoints (e.g., `169.254.169.254`).
2. **Unverified payloads:** receivers cannot tell whether a webhook genuinely came from this service.
3. **Latency and cascading failure:** a slow or down downstream webhook must never roll back a valid seat registration or promotion.

## Decision

1. Implement `WebhookNotificationAdapter` behind the existing `NotificationAdapter` port in `src/waitlist_app/adapters/webhook.py`, wrapped by `AdapterNotificationObserver` inside `src/waitlist_app/factory.py`.
2. Use the Python 3.12 standard library only (`urllib.request`, `ipaddress`, `socket`, `hmac`, `hashlib`, `json`) to keep the Vercel cold-start footprint minimal and avoid adding new runtime dependencies.
3. Inject an optional `transport` callable into `WebhookNotificationAdapter` so tests run deterministically offline without monkeypatching sockets or hitting the internet.
4. Enforce **NFR-5** (HTTPS-only + DNS-resolved IP range rejection both at construction time and before sending, with an explicit `allow_private_urls=False` default), **NFR-6** (HMAC-SHA256 `X-Waitlist-Signature` over exact JSON bytes), **NFR-7** (bounded timeout default `3.0s` + fail-open error logging), and **NFR-8** (no secret values in logs or errors).

## Consequences

- **Positive:** `WaitlistService` and all FastAPI route handlers remain unchanged — proving the Part I `Observer` + `Adapter` seams work.
- **Positive:** Security requirements live directly in the testable adapter rather than scattered across callers.
- **Trade-off:** Synchronous stdlib `urllib` delivery adds up to `timeout` seconds on a slow webhook during serverless request handling. For high-throughput production systems, a durable queue/outbox would replace direct dispatch behind the same `NotificationAdapter` port.
- **Residual risk:** Time-of-check/time-of-use DNS rebinding between validation and `urllib` socket connect is reduced by re-validating before dispatch, but a hardened multi-tenant service should additionally pin the resolved IP or egress through a proxy.
