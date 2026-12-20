# AGENTS.md — Event Sign-up & Waitlist Service

Instructions for coding agents working in `examples/waitlist-app/`. Keep this file concise, factual, and aligned with `docs/`.

<!-- ANCHOR: agents_scope -->
## Scope and System Boundaries

This service manages fixed-capacity events, seat registrations, overflow waitlists, cancellation-triggered promotions, and outbound notifications. It is deployed as a FastAPI application on Vercel Python serverless functions (`api/index.py`).

- **Inbound actors:**
  - **Organiser** (`X-API-Key` matching `ORGANISER_API_KEY`): creates, opens, and cancels events.
  - **Attendee** (`X-API-Key` matching `ATTENDEE_API_KEY`): reads events, registers (with optional `Idempotency-Key`), and cancels registrations.
- **Outbound boundaries (see `docs/diagrams/context.mmd` and `docs/diagrams/c4-containers.mmd`):**
  - **Persistence:** `InMemory` (tests/dev), `SQLite` (local persistence), or managed `Postgres` (Vercel production via `DATABASE_URL`). Never persist production state to the local filesystem.
  - **Notifications:** structured console logging (default) and optional signed outbound HTTPS webhooks.
- **Out of scope:** payments, recurring events, multi-tenant SSO, and editing the ebook prose outside `examples/waitlist-app/` (except mirrored diagrams in `../../diagrams/`).
<!-- ANCHOR_END: agents_scope -->

<!-- ANCHOR: agents_invariants -->
## Architectural Invariants (Non-Negotiable)

1. **Data access only via `EventRepository`** (`src/waitlist_app/ports/repositories.py`, ADR-0001). Never import `sqlite3` or `psycopg` in `api/`, `services/`, or `domain/`.
2. **Promotion policy only via `PromotionStrategy`** (`src/waitlist_app/domain/strategies.py`, ADR-0002). Keep `FifoPromotionStrategy` as the default when `PROMOTION_STRATEGY` is unset or `fifo`.
3. **Outbound notifications only via `NotificationAdapter` / `NotificationObserver`** (`src/waitlist_app/ports/notifications.py`, ADR-0003). Do not perform HTTP requests from routes or `WaitlistService`.
4. **Single composition root:** wire all adapters and strategies in `src/waitlist_app/factory.py`.
5. **Preserve public API compatibility:** never weaken, delete, or rewrite `tests/test_characterisation.py` to make a feature pass.
6. **Zero unapproved runtime dependencies:** prefer the Python 3.12 standard library for new adapters.
7. **Security baseline:** validate all external URLs against SSRF before connecting and disable automatic HTTP redirects on outbound requests (ADR-0003), use `hmac.compare_digest` for key checks, parameterise all SQL queries, and never log secrets or API keys.
8. **Keep docs in sync:** when changing state enums, `Protocol` methods, or container components, update the matching `.mmd` files in both `docs/diagrams/` and `../../diagrams/` in the same commit.
<!-- ANCHOR_END: agents_invariants -->

## Repository Map

- `docs/specs/event-signup-waitlist.md` — v1 baseline specification (UC-1..UC-4, NFR-1..NFR-4)
- `docs/specs/vip-priority-and-webhooks.md` — Step 2 feature specification (UC-5..UC-6, NFR-5..NFR-8)
- `docs/adr/0001-repository-and-adapter-for-vercel-persistence.md` — persistence port & Vercel storage decision
- `docs/adr/0002-waitlist-promotion-strategy-and-idempotency.md` — promotion strategy seam & idempotency
- `docs/adr/0003-webhook-delivery-and-ssrf-boundaries.md` — webhook signing, SSRF, and timeout boundaries
- `docs/diagrams/context.mmd` — system context diagram
- `docs/diagrams/c4-containers.mmd` — container view
- `docs/diagrams/waitlist-state.mmd` — event & registration state machine
- `docs/diagrams/signup-sequence.mmd` — registration, waitlist, and promotion sequence
- `docs/diagrams/domain-class.mmd` — domain classes and port protocols

## Verification Commands

Run all four checks before reporting work complete:

```bash
uv run ruff check .
uv run mypy src tests
uv run pytest -v
python ../../scripts/check_drift.py
```

When changing live-included code blocks, preserve existing `# ANCHOR:` / `# ANCHOR_END:` comments.
