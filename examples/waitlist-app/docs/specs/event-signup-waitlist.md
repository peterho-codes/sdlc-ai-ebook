# Specification: Event Sign-up & Waitlist Service

**Status:** Baseline (Part I — Ch 3)
**Tag:** `ch03`

## 1. User Stories

- **US-1 (Organiser):** As an event organiser, I want to create an event with a fixed seat capacity and open it for registration so that attendees can book seats without overbooking.
- **US-2 (Attendee):** As an attendee, I want to register for an open event — and automatically join a waitlist if it is full — so that I do not lose my place when seats fill up.
- **US-3 (Attendee):** As an attendee, I want to cancel my confirmed registration so that the earliest waitlisted attendee is automatically promoted into my seat.
- **US-4 (Organiser):** As an organiser, I want to cancel an event so that no further registrations are accepted and all active attendees are notified.

## 2. MoSCoW Prioritisation

| Priority | Capability | Mapped Story |
|---|---|---|
| **Must** | Create, view, open, and cancel events | US-1, US-4 |
| **Must** | Register attendee (`CONFIRMED` if seat available, else `WAITLISTED`) | US-2 |
| **Must** | Prevent double-booking for the same email on an active event | US-2 |
| **Must** | Idempotent registration replay via `Idempotency-Key` | US-2 (NFR-2) |
| **Must** | Cancel registration and automatically promote next waitlisted attendee (FIFO) | US-3 |
| **Must** | Role-based API-key authorisation (`organiser` vs. `attendee`) | NFR-4 |
| **Should** | Notification hook on confirmation, waitlist entry, promotion, and cancellation | US-2, US-3, US-4 |
| **Could** | VIP priority promotion strategy *(reserved for Step 2 / Part III)* | US-3 |
| **Won't (v1)** | Payment processing, recurring events, multi-tenant SSO | Out of scope |

## 3. Use Cases

### UC-1: Create and Open Event
- **Primary actor:** Organiser
- **Preconditions:** Authenticated with `organiser` API key.
- **Main flow:**
  1. Organiser submits event title and `capacity` (integer >= 1).
  2. Service creates event in `DRAFT` status.
  3. Organiser opens the event; status transitions `DRAFT → OPEN`.
- **Exceptions:**
  - `capacity < 1`: reject with validation error (`422`).
  - Attempting to open a non-`DRAFT` event: reject with conflict (`409`).

### UC-2: Register for Event / Join Waitlist
- **Primary actor:** Attendee (or Organiser)
- **Preconditions:** Event exists and is in `OPEN` or `FULL` status.
- **Main flow:**
  1. Caller submits `attendee_name`, `email`, optional `tier` (`STANDARD` / `VIP`), and optional `Idempotency-Key` header.
  2. If `Idempotency-Key` already exists for this event, return the existing registration verbatim (no duplicate seat consumed, no duplicate notification).
  3. If `email` already has an active (`CONFIRMED`, `WAITLISTED`, or `PROMOTED`) registration for this event, reject with conflict (`409`).
  4. If active confirmed/promoted seats < `capacity`, save registration as `CONFIRMED`; if this fills the final seat, transition event `OPEN → FULL`.
  5. Otherwise, save registration as `WAITLISTED`.
  6. Emit notification event to registered observers.
- **Exceptions:**
  - Event not found (`404`).
  - Event is `DRAFT` or `CANCELLED` (`409`).

### UC-3: Cancel Registration and Auto-Promote
- **Primary actor:** Attendee (or Organiser)
- **Preconditions:** Registration exists for the event and is not already `CANCELLED`.
- **Main flow:**
  1. Mark registration status as `CANCELLED`.
  2. If the cancelled registration held a seat (`CONFIRMED` or `PROMOTED`), ask the configured `PromotionStrategy` to choose the next `WAITLISTED` registration (FIFO in v1).
  3. If a waitlisted candidate exists, transition it `WAITLISTED → PROMOTED` and emit a `REGISTRATION_PROMOTED` notification.
  4. Otherwise, if event was `FULL`, transition event `FULL → OPEN`.
  5. Emit `REGISTRATION_CANCELLED` notification.
- **Exceptions:**
  - Registration already `CANCELLED` (`409`).
  - Event or registration not found (`404`).

### UC-4: Cancel Event
- **Primary actor:** Organiser
- **Preconditions:** Authenticated with `organiser` API key; event is not already `CANCELLED`.
- **Main flow:**
  1. Transition event status to `CANCELLED`.
  2. Emit `EVENT_CANCELLED` notification.
- **Exceptions:**
  - Event already `CANCELLED` (`409`).

## 4. Non-Functional Requirements (NFRs)

| ID | Category | Requirement | Verification |
|---|---|---|---|
| **NFR-1** | Performance | Single registration and cancellation endpoints target p95 < 200 ms under warm serverless execution (excluding cold start and external webhook latency). | Benchmark / load check |
| **NFR-2** | Idempotency | Duplicate `POST /events/{id}/registrations` requests carrying the same `Idempotency-Key` return the original registration without consuming another seat or re-firing notifications. | Unit, contract, and API tests |
| **NFR-3** | Auditability | Every state transition (`CONFIRMED`, `WAITLISTED`, `PROMOTED`, `CANCELLED`) emits a structured `NotificationEvent` containing event ID, registration ID, timestamp, and event type. | Service observer spy tests |
| **NFR-4** | Authorisation & Security | Protected endpoints require `X-API-Key` verified with constant-time comparison (`hmac.compare_digest`). Organiser-only actions (`POST /events`, `open`, `cancel`) reject attendee keys with `403`. Missing/invalid keys return `401`. All SQL queries are parameterised. | API AppSec tests & code review |

## 5. Traceability Matrix

| Requirement | Use Case | Target Module | Test Suite |
|---|---|---|---|
| US-1 | UC-1 | `services/waitlist_service.py`, `api/app.py` | `test_waitlist_service.py`, `test_api.py` |
| US-2 | UC-2 | `domain/models.py`, `services/waitlist_service.py` | `test_state_machine.py`, `test_waitlist_service.py` |
| US-3 | UC-3 | `domain/strategies.py`, `services/waitlist_service.py` | `test_waitlist_service.py`, `test_repository_contract.py` |
| US-4 | UC-4 | `domain/models.py`, `api/app.py` | `test_waitlist_service.py`, `test_api.py` |
| NFR-2 | UC-2 | `ports/repositories.py`, `adapters/*_repo.py` | `test_repository_contract.py`, `test_api.py` |
| NFR-3 | UC-2..4 | `ports/notifications.py`, `services/waitlist_service.py` | `test_waitlist_service.py` |
| NFR-4 | UC-1..4 | `api/app.py`, `adapters/sqlite_repo.py`, `adapters/postgres_repo.py` | `test_api.py` |
