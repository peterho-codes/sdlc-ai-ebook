# ADR 0002 — Waitlist Promotion Strategy and Idempotency

- **Status:** Accepted
- **Date:** 2026-12-20
- **Milestone:** `ch04`

## Context

In v1, cancelling a confirmed seat promotes the earliest waitlisted attendee (FIFO). A planned follow-up feature (Step 2 / Part III) introduces VIP priority promotion without rewriting core cancellation workflows.

In addition, HTTP clients retry `POST /events/{event_id}/registrations` on transient timeouts. Without idempotency handling, a retry could consume a second seat or produce a confusing `409 Conflict`.

## Decision

1. **Strategy seam:** Define a `PromotionStrategy` `Protocol` in `src/waitlist_app/domain/strategies.py` with `select_next(waitlisted) -> Registration | None`. Ship `FifoPromotionStrategy` as the v1 default, injected into `WaitlistService`.
2. **Idempotency key:** Accept an optional `Idempotency-Key` header on registration creation. Persist `(event_id, idempotency_key)` on the `Registration` record and check it before duplicate-email or capacity rules. Replays return the original registration without emitting duplicate notifications.

## Consequences

- **Positive:** Adding VIP priority promotion later requires adding a new strategy class and wiring it in the factory — existing service and repository code remains untouched.
- **Positive:** Retries are safe under unreliable networks (satisfies NFR-2).
- **Trade-off:** `EventRepository` must support `get_registration_by_idempotency_key(event_id, key)` and deterministic ordering by insertion sequence.
