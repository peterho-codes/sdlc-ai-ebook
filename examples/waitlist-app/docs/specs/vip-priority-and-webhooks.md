# Feature Specification: VIP Priority Waitlist Promotion & Signed Webhooks

**Status:** Ready for implementation (Step 2 / Part II bridge)
**Target Milestone:** `ch09`

## 1. Purpose

Extend the v1 Event Sign-up & Waitlist Service using the seams designed in Part I without modifying `WaitlistService` core workflows or breaking existing v1 response contracts (`tests/test_characterisation.py`).

## 2. Use Cases

### UC-5: VIP Priority Waitlist Promotion
- **Primary actor:** Organiser (via configuration) / Attendee (via `tier: "VIP"` registration field, already present in v1)
- **Preconditions:** Event is `FULL` with one or more `WAITLISTED` registrations; `PROMOTION_STRATEGY=vip` is configured.
- **Main flow:**
  1. A confirmed or promoted registration is cancelled.
  2. `WaitlistService` calls `PromotionStrategy.select_next(waitlisted)`.
  3. `VipPriorityPromotionStrategy` selects the earliest waitlisted registration with `tier == AttendeeTier.VIP` (ordered by monotonic `seq`, then `created_at`, then `id`).
  4. If no `VIP` registration is waitlisted, it falls back to the earliest `STANDARD` registration using the same tie-breaker order.
  5. If the waitlist is empty, it returns `None`.
- **Configuration contract (`src/waitlist_app/factory.py`):**
  - Read `PROMOTION_STRATEGY` env var (default `"fifo"`, stripped and lower-cased).
  - `"fifo"` → `FifoPromotionStrategy()`.
  - `"vip"` → `VipPriorityPromotionStrategy()`.
  - Any other value → raise `ValueError` with a clear message naming valid options (`'fifo'`, `'vip'`).
- **Live book anchor:** Wrap `VipPriorityPromotionStrategy` in `src/waitlist_app/domain/strategies.py` between `# ANCHOR: vip_promotion_strategy` and `# ANCHOR_END: vip_promotion_strategy`.

### UC-6: Signed Outbound Webhook Notification Adapter
- **Primary actor:** Downstream integration (email service, Slack bridge, or event analytics webhook)
- **Preconditions:** `WEBHOOK_URL` env var is set to a valid HTTPS destination (or `allow_private_urls=True` is explicitly passed in Python for local testing).
- **Main flow:**
  1. `WaitlistService` emits a `NotificationEvent` to all registered observers.
  2. `AdapterNotificationObserver` invokes `WebhookNotificationAdapter.send(event)`.
  3. The adapter serialises a JSON payload containing `event_type`, `event_id`, `registration_id`, `recipient_email`, and `occurred_at` (ISO-8601 UTC string) as UTF-8 bytes.
  4. The adapter re-validates the destination URL against SSRF rules (NFR-5).
  5. Headers include `Content-Type: application/json`, and when `secret` is non-empty, `X-Waitlist-Signature: sha256=<hexdigest>` computed using HMAC-SHA256 over the exact UTF-8 JSON body bytes (NFR-6).
  6. The payload is dispatched via an injectable `transport(url, body, headers, timeout) -> int` callable (defaulting to a stdlib `urllib.request` POST implementation with the configured timeout).
  7. Non-2xx status codes, network errors, and timeouts are logged cleanly without raising out of `send()` (NFR-7).
- **Configuration contract (`src/waitlist_app/factory.py`):**
  - Always attach `AdapterNotificationObserver(ConsoleNotificationAdapter())`.
  - When `WEBHOOK_URL` is non-empty (stripped), additionally attach `AdapterNotificationObserver(WebhookNotificationAdapter(...))` using:
    - `WEBHOOK_URL`
    - `WEBHOOK_SECRET` (default `""`)
    - `WEBHOOK_TIMEOUT_SECONDS` (float, default `3.0`)
- **Live book anchor:** Wrap `WebhookNotificationAdapter` in `src/waitlist_app/adapters/webhook.py` between `# ANCHOR: webhook_adapter` and `# ANCHOR_END: webhook_adapter`.

## 3. Non-Functional Requirements (NFRs)

| ID | Category | Requirement | Verification |
|---|---|---|---|
| **NFR-5** | SSRF Defence | Reject URLs whose scheme is not `https` (unless `allow_private_urls=True`, which permits `http`/`https`). Reject URLs with missing hostnames, embedded credentials (`user:pass@`), or hostnames/IPs resolving to loopback, private, link-local, multicast, reserved, or unspecified addresses (`ip.is_private`, `is_loopback`, `is_link_local`, `is_multicast`, `is_reserved`, `is_unspecified`) unless `allow_private_urls=True`. Validate at `__init__` **and** immediately before dispatching in `send()`. | Unit tests covering `http://`, `localhost`, `127.0.0.1`, `::1`, `10.0.0.1`, `169.254.169.254`, credentials in URL, DNS resolution mocking, and allowed public IP |
| **NFR-6** | Integrity / Signing | When `secret` is non-empty, send `X-Waitlist-Signature: sha256=<hex>` using `hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()` over the exact transmitted bytes. Omit the signature header when `secret` is empty. | Unit tests verifying exact HMAC digest against transmitted body bytes and header omission when secret is empty |
| **NFR-7** | Fault Isolation | `send()` must never raise on transport exceptions (`OSError`, `TimeoutError`, `URLError`, `RuntimeError`), invalid status codes (`>= 300` or `< 200`), or runtime SSRF validation failures after construction; log a warning without disrupting `WaitlistService` callers. | Unit + service integration tests proving registration and promotion succeed when webhook fails or times out |
| **NFR-8** | Secret Hygiene | Never include `secret` (or raw `Authorization` / API key values) in log messages or exception strings. | Unit test capturing logs via `caplog` and asserting secret string never appears on success or failure |

## 4. Constraints & Architecture Updates

- **Zero new runtime dependencies:** use Python 3.12 stdlib only (`urllib.request`, `urllib.parse`, `ipaddress`, `socket`, `hmac`, `hashlib`, `json`, `logging`).
- **Existing tests:** `tests/test_characterisation.py` must remain completely untouched.
- **Diagrams:** update `../../diagrams/domain-class.mmd` and `../../diagrams/c4-containers.mmd` — and copy identically to `docs/diagrams/` — so `VipPriorityPromotionStrategy` and `WebhookNotificationAdapter` appear in the repo architecture views.
- **No direct modification of `WaitlistService`:** prove the Part I seams (`PromotionStrategy` and `NotificationAdapter`) absorb both features cleanly.

## 5. Traceability Matrix

| Requirement | Module | Tests |
|---|---|---|
| UC-5 | `src/waitlist_app/domain/strategies.py`, `src/waitlist_app/factory.py` | `tests/test_vip_and_webhooks.py` |
| UC-6 | `src/waitlist_app/adapters/webhook.py`, `src/waitlist_app/factory.py` | `tests/test_vip_and_webhooks.py` |
| NFR-5 | `src/waitlist_app/adapters/webhook.py` | `tests/test_vip_and_webhooks.py` |
| NFR-6 | `src/waitlist_app/adapters/webhook.py` | `tests/test_vip_and_webhooks.py` |
| NFR-7 | `src/waitlist_app/adapters/webhook.py` | `tests/test_vip_and_webhooks.py` |
| NFR-8 | `src/waitlist_app/adapters/webhook.py` | `tests/test_vip_and_webhooks.py` |
