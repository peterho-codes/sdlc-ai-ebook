# 3. Requirements: Stories, Use Cases, Priorities

You can recover cheaply from a poor database choice. Refactor it behind an interface, migrate the rows over a quiet weekend, and move on. You rarely recover cheaply from building the wrong feature for six weeks — or shipping a clean happy path without specifying what happens on a retry, an unauthorised call, or a race for the final seat. The cost is never just wasted code. It is lost schedule, eroded trust, and the incident triggered by a constraint everyone assumed was obvious.

Requirements engineering closes the gap between what stakeholders need and what your team believes they need *before* guesswork hardens into production code. In a traditional SDLC, clear requirements keep humans aligned. In an agentic SDLC, they become the written contract that stops a fast, stateless coding agent from filling every blank with a plausible mistake. Chapters 4 through 8 inherit the precision — or ambiguity — you leave here.

---

## 3.1 What a Requirement Actually Is

A **requirement** is an agreed statement of a stakeholder need: either a **behaviour** the system must exhibit or a **property** it must maintain while doing so. It states *what* must be true and *why* it matters, never *how* to implement it.

When a stakeholder asks to "add a dropdown" or "cache lookups in Redis," they are handing you a design dressed as a need. Peel back the mechanism to expose the problem underneath: "I need to pick one active event without mistyping its ID," or "check-in stays under 200 ms at peak." Once the need stands on its own, the team can often find a simpler, safer solution.

### The requirements cycle

Requirements are *discovered*, not collected once and filed away. They move through a repeating loop that slows as understanding stabilises:

1. **Elicit** — uncover needs from stakeholders, live workflows, tickets, logs, and constraints.
2. **Analyse** — organise requests, surface conflicts, name assumptions, and separate needs from premature solutions.
3. **Specify** — write agreed behaviour and quality constraints in a form the team can review and test.
4. **Validate** — check the spec against walkthroughs, demos, and working increments, feeding corrections back into elicitation.

Working software is your sharpest validation tool. People spot a missing rule within seconds of exercising a running endpoint. Each agile iteration (Chapter 2) is simply one pass around this loop.

### Why requirements fail

Six recurring hazards account for most requirements defects:

- **Tacit knowledge.** Experts follow rules they never wrote down; watching real work reveals manual workarounds interviews miss.
- **The unstated obvious.** Constraints that feel self-evident ("no duplicate bookings") stay unsaid until production breaks.
- **Solutions as needs.** Accepting UI or infrastructure prescriptions locks in unexamined assumptions.
- **Conflicting stakeholders.** Speed, security, and cost pull apart; phrasing never fixes a trade-off — an owner must decide and record it.
- **Ambiguous language.** "Fast," "reliable," and "secure" are placeholders for arguments nobody has settled yet.
- **Change.** Regulations, users, and markets move; frozen specs quietly go stale.

One habit cuts across all six traps: **log your assumptions explicitly** the moment you notice yourself making one (*"we assume an attendee can only hold one active registration per email per event"*). An assumption is just a question you have not asked a stakeholder yet. Resolve it early before building validation rules or database constraints on top of a guess.

### Functional versus quality requirements

Separate every requirement into one of two families because each is written and verified differently:

- **Functional requirements** state *behaviour*: what the system does for a given input ("cancelling a confirmed seat promotes the earliest waitlisted attendee"). Test them with concrete examples.
- **Non-functional requirements (NFRs)** — or **quality requirements** — state *properties*: latency, idempotency, auditability, authorisation, and availability.

NFRs fail often because vague prose hides them. Attach a **fit criterion** — a measurable threshold or binary check — to every quality requirement so "done" is settled by a test, never an argument.[^1]

---

## 3.2 User Stories, Acceptance Criteria, and Features

Written formats should match the job. Two structures anchor daily product work: **user stories** for small, discoverable slices, and **system features** for the capabilities grouping them.

### User stories and the Connextra format

A **user story** captures a need concisely enough to spark discussion rather than pretend every detail is settled. The Connextra template[^2] is:

> **As a** *\<role\>*, **I want** *\<capability\>*, **so that** *\<benefit\>*.

The **role** names who benefits; the **capability** names observable behaviour; the **so that** clause captures the *why*. When a benefit merely repeats the capability ("so that I can click cancel"), you have not found the goal yet — investigate further or cut the card.

Ron Jeffries framed healthy stories as three C's: **Card** (the reminder), **Conversation** (the discussion exposing edge cases), and **Confirmation** (acceptance criteria proving completion).[^3] Skip the second and third and you only trade a long bad spec for a short bad one.

### Auditing readiness with INVEST

Run each card through Bill Wake's **INVEST** diagnostic before pulling it into a sprint:[^4]

| Criterion | Check | Fix when failing |
|---|---|---|
| **I — Independent** | Can it ship without another unstarted card? | Merge coupled cards or reorder boundaries. |
| **N — Negotiable** | Does it leave implementation open? | Remove UI or schema prescriptions. |
| **V — Valuable** | Does a stakeholder perceive the outcome? | Tie chores to the risk they retire, or track as tech tasks. |
| **E — Estimable** | Can the team roughly gauge its size? | Run a short investigation (*spike*) first. |
| **S — Small** | Does it fit comfortably in one iteration? | Split large cards along independent rules. |
| **T — Testable** | Can you state how to verify it upfront? | Turn vague words into concrete criteria. |

INVEST is a diagnostic, not a gate: an untestable story flags ambiguity; an oversized one hides multiple decisions.

One warning catches real-world friction early: never treat a technical refactor as a user story just to squeeze it onto the sprint board. "Extract `EventRepository`" delivers real engineering value — swapping SQLite locally for Postgres on Vercel — yet no attendee asked for it. Track pure enablers honestly as engineering tasks linked to the risk or NFR they unlock.

### Given / When / Then acceptance criteria

**Behaviour-Driven Development (BDD)**[^5] expresses acceptance criteria using **Gherkin** syntax:[^6] **Given** (starting state), **When** (single action), **Then** (observable result).

```gherkin
Feature: Event registration and waitlist overflow
  So that attendees keep their place when seats sell out,
  open events accept bookings and queue overflow requests.

  Scenario: Final seat fills the event
    Given an OPEN event with capacity 2 and 1 CONFIRMED registration
    When a new attendee registers with a unique email
    Then the registration is saved as CONFIRMED
    And the event transitions to FULL

  Scenario: Duplicate email is rejected on an active event
    Given an OPEN event with a CONFIRMED registration for "ada@example.org"
    When another registration arrives for "ada@example.org" without the same Idempotency-Key
    Then the request is rejected with status 409
```

Keep scenarios declarative, use domain terms (`OPEN`, `FULL`, `CONFIRMED`), keep one `When` per scenario, and cover both happy path and sharp edge cases. Clean scenarios map straight to automated tests (Chapter 7), becoming **executable specifications**.

### System features and story limits

A **system feature** groups related stories into a user-meaningful capability ("waitlist management"). Keep features user-facing, independently valuable, decomposable into INVEST stories, and tied to a stakeholder goal. Hold both levels: features for roadmaps, stories for weekly commits.

Still, stories are not universal. Three kinds of requirement outgrow `As a... I want... so that...`:

- **Cross-cutting NFRs.** "All SQL is parameterised" and "`401` on missing keys" span every endpoint; isolate them as dedicated NFR rows (§3.5).
- **Branching multi-step flows.** Retries, status transitions, and conflict errors overflow a card; write **use cases** (§3.4).
- **Regulatory or contractual precision.** Legally binding wording demands explicit specs and sign-off.

---

## 3.3 Prioritising with MoSCoW

A tidy backlog still leaves the Monday-morning question: when demand beats capacity, what ships first? Without explicit prioritisation, everything feels urgent, dates slip silently, and cosmetic polish crowds out essential checks.

**MoSCoW** — from the DSDM agile framework[^7] — sorts scope into four blunt buckets (the lowercase *o*'s only make it pronounceable):

| Bucket | Meaning | If it slips |
|---|---|---|
| **Must have** | Non-negotiable core; without it the release is broken, unsafe, or illegal. | Delay launch; never ship broken. |
| **Should have** | Important and painful to omit, though a workable release exists without it. | Push hard; defer only if forced. |
| **Could have** | Useful polish at modest cost. | Cut first — your **scope buffer**. |
| **Won't have (this time)** | Explicitly out of scope for this release. | Stops silent scope creep. |

DSDM recommends capping **Must** work at roughly **60%** of capacity.[^7] That margin is shock absorption: if every item is **Must**, the first surprise breaks the release promise. Holding real **Should** and **Could** headroom lets you protect dates and quality together. Recording **Won't have (this time)** explicitly ("payment processing, recurring events, multi-tenant SSO") prevents rejected requests from returning disguised next sprint — and stops coding agents from gold-plating out-of-scope features.

> **Principle.** Prioritisation is only real when it hurts. If nothing appealing moves to **Should**, **Could**, or **Won't**, you have written a wish list, not a plan.

---

## 3.4 Use Cases: Actors, Flows, and Failure Guarantees

A story states *that* an attendee wants a seat; building it immediately raises twenty questions about statuses, duplicate emails, retries, and ownership. A **use case** answers them by narrating one complete goal from trigger to outcome — including failure modes — in plain domain language.[^8]

### 3.4.1 Actors and goals draw the boundary

An **actor** is any external role interacting across the system boundary. Model **roles, not individuals** (the same person uses an `organiser` key to open an event and acts as an `attendee` elsewhere), and separate **primary actors** (who initiate a goal of their own) from **supporting actors** (external systems called to finish the work, such as a webhook endpoint).

State **goals** as real-world outcomes ("register for an event"), never UI clicks ("press Sign Up"), so requirements survive interface redesigns. Draft a one-page **actor–goal table** before writing prose:

| Primary actor | Goal (use case) |
|---|---|
| Organiser | Create and open an event |
| Attendee (or Organiser) | Register for an event or join the waitlist |
| Attendee (or Organiser) | Cancel a registration and auto-promote |
| Organiser | Cancel an event and notify participants |

### 3.4.2 Basic flows at the boundary level

A **basic flow** (main success scenario) records the shortest optimistic path assuming valid input, working dependencies, and available seats. Write it first so every later exception has a numbered step to branch from.

Hold each step at the **observable boundary level** — free of internals:

- *Too vague:* "The attendee signs up." (Untestable.)
- *Too concrete:* "FastAPI validates via Pydantic and runs `INSERT` under `BEGIN IMMEDIATE`." (Design, not requirement; blocks swapping SQLite for Postgres.)
- *Just right:* "Caller submits `attendee_name`, `email`, optional `tier`, and optional `Idempotency-Key`. If seats remain, the service saves the registration as `CONFIRMED`."

### 3.4.3 Alternative flows

Production incidents live off the happy path. **Alternative flows** put failure handling on the record using three narrow structures:

- **Specific alternative flows** branch at one numbered step under a stated condition, handle it, and either exit or name a **resumption point** in the basic flow. For instance, in `UC-2`, checking an existing `email` branches at step 3, returns `409`, and stops.
- **Extension points** mark a named hook where optional, separable behaviour may attach without cluttering the core narrative. Waitlist notification delivery or VIP promotion scoring fit cleanly as extensions rather than nested `if` blocks inside a booking flow.
- **Bounded alternative flows** apply across a *range* of steps (timeouts, network drops, lost connections across steps 2–5) so you state rollback behaviour once instead of copying it five times.

Pick the narrowest structure that fits to prevent duplication and drift. Copies of error handling spread across five steps always fall out of sync on the first edit.

### 3.4.4 Template and failure guarantees

A consistent template ensures you never omit preconditions or failure outcomes:[^8]

- **ID & Title** — stable key and verb-phrase goal (`UC-2: Register for Event / Join Waitlist`).
- **Primary / Supporting actors** — caller and external participants.
- **Preconditions** — what holds before step 1 (auth, valid status).
- **Main flow** — 3–10 numbered boundary-level steps (split if longer).
- **Exceptions / Alternative flows** — step-anchored deviations and exact responses.
- **Postconditions (on success)** — guaranteed new state.
- **Postconditions (on failure)** — the **failure guarantee**: what must remain uncorrupted when a step fails.

Failure guarantees earn the highest return. "On a `409` duplicate email or rejected replay, no seat is consumed and no duplicate notification fires" tells developers where transaction boundaries belong and tells testers exactly what invariant to assert under fault injection. Whenever a state-changing endpoint touches seats, money, or permissions, ask *what must stay untouched when step 4 explodes?* — and write that answer down.

Draft use cases in **three passes**: (1) lock the actor–goal table, (2) stabilise the basic flow, and (3) walk every step asking *"what else can go wrong?"* to fill alternatives and postconditions. Writing exceptions before the spine settles just creates renumbering churn.

| Pass | Deliverable | Why this order matters |
|---|---|---|
| **1. Breadth** | Actor–goal table | Exposes missing roles and keeps scope on one page. |
| **2. Spine** | Numbered basic flow (3–10 steps) | Aligns domain experts before edge-case debates begin. |
| **3. Robustness** | Alternatives + success/failure guarantees | Turns every failure into a testable requirement. |

### 3.4.5 Use-case diagrams as a map

For larger services, a UML **use-case diagram**[^9] provides a quick scope index: actors outside the boundary box, goal ovals inside, solid participation lines, and two dashed arrows:

- **`«include»`** — mandatory shared behaviour extracted so base cases stay DRY (the base depends on the included case).
- **`«extend»`** — optional conditional behaviour attached at an extension point (the base remains complete on its own).

Treat it as a **map of goals, never a flowchart**. Sequence arrows, loops, and branches belong in numbered flows or sequence diagrams (Chapter 5).

---

## 3.5 Non-Functional Requirements: The First Constraints to Break

Inspect any pull request written under deadline pressure — by a hurried developer *or* a coding agent — and see what survives. The happy path almost always works. What silently vanishes are the **NFRs**: missing `Idempotency-Key` checks that double-book retries, bare `"ok"` logs with no transition record, missing `403` role guards letting attendees cancel events, or blocking outbound calls wedged inside write endpoints.

Unstated NFRs break first for both humans and agents for three reasons:

1. **Invisible until violated.** Nobody catches missing idempotency in a tidy single-shot `localhost` demo. It surfaces when mobile traffic retries across a flaky network.
2. **Happy-path bias.** Tickets describe user clicks, not system invariants. Coding agents amplify that bias because they optimise for the prompt and echo public repositories where toy examples routinely omit constant-time comparisons, idempotency, and audit trails.
3. **Vague wording.** "Fast and secure" gives neither a reviewer nor CI anything concrete to reject.

Promote critical NFRs into numbered specification rows with fit criteria and named verification methods. Four belong on almost every backend service:

### Latency

Specify **three facts, never an adjective**: **percentile**, **threshold**, and **operating boundary**. *"Single registration and cancellation endpoints target p95 < 200 ms under warm serverless execution (excluding cold start and external webhook latency)"* is measurable and honest. Naming exclusions stops benchmarks from chasing noise and forces slow webhooks off the synchronous write path.

### Idempotency

Networks drop responses after servers commit writes; clients retry automatically. Define the exact **idempotency contract**: endpoint, header (`Idempotency-Key`), uniqueness scope (per event), and replay outcome — return the stored registration verbatim *without* consuming another seat or re-firing notifications. State **ordering** explicitly: check `Idempotency-Key` *before* duplicate `email`, or legitimate retries wrongly fail with `409`.

### Auditability

When a booking vanishes or a waitlist jumps order, unstructured `"done"` strings tell support nothing. Require structured event records capturing `event_id`, `registration_id`, timestamp, and event type (such as `REGISTRATION_PROMOTED` or `EVENT_CANCELLED`) — and forbid API keys, tokens, or secrets in payloads and warning logs. Early audit requirements naturally motivate clean observer seams (Chapter 6).

### Authorisation

Cooperative stories never ask to reject unauthorised callers; invert the question deliberately. Specify:

- **`401` vs. `403`:** missing or invalid credentials return `401 Unauthorized`; valid credentials lacking role permission return `403 Forbidden`.
- **Constant-time verification:** compare secrets with `hmac.compare_digest` rather than `==`.
- **Server-side enforcement:** check roles on *every* protected endpoint, never only in the UI.
- **Parameterised SQL:** eliminate injection at the persistence seam.

Stating all four explicitly puts security into commit one instead of a rushed post-launch pass. Chapter 7 expands this into a full application-security baseline.

| NFR category | Vague ask (fails) | Testable fit criterion | First failure mode if omitted |
|---|---|---|---|
| **Latency** | "Make bookings fast" | p95 < 200 ms, warm serverless, excluding webhooks | Slow external calls block seat writes and trigger timeouts |
| **Idempotency** | "Handle retries safely" | Same `Idempotency-Key` returns original record, zero extra seats | Flaky mobile retries double-book seats and double-notify |
| **Auditability** | "Log activity" | Structured event: IDs, timestamp, event type; no secrets | Impossible to trace who promoted or cancelled a booking |
| **Authorisation** | "Keep it secure" | `X-API-Key` via `hmac.compare_digest`; `401` vs. `403`; parameterised SQL | Attendee key cancels events; timing leaks or SQL injection |

Notice the recurring lesson for teams using coding agents: every row in the rightmost column is a defect that passes casual happy-path demos yet breaks immediately under real production traffic or adversarial input. Explicit NFR rows shift those failures from post-incident forensics back into automated pre-merge checks.

---

## 3.6 Requirements Traceability Without the Paperwork

**Requirements traceability** connects every story, use case, and NFR both *forward* to code and passing tests, and *backward* from any failing test or changed line to the requirement justifying it.[^10]

- **Forward traceability** answers *"are we done?"* — every **Must** and NFR maps to an automated check.
- **Backward traceability** answers *"what breaks if this changes?"* — a key names every affected module and test.

| Link | Location | Connection |
|---|---|---|
| Requirement (`US-2`, `NFR-2`) | `docs/specs/event-signup-waitlist.md` | Stable anchor ID |
| Flow (`UC-2`) | Same spec | Steps & exceptions |
| Code | `src/waitlist_app/...` | Implements contract |
| Tests | `tests/test_*.py` | Executes checks |
| PR / commit | Git history | Cites requirement ID |

Never maintain a separate post-hoc spreadsheet — it becomes fiction within a month. Keep lightweight traceability beside the code and verify links automatically in CI (Chapter 9).

---

## 3.7 Running Example: Event Sign-up & Waitlist Service (Tag `ch03`)

Across this book we build the **Event Sign-up & Waitlist Service** under `examples/waitlist-app/`. At tag `ch03`, the baseline specification lives verbatim in `examples/waitlist-app/docs/specs/event-signup-waitlist.md` — reproduced below so every identifier, status, header, and table matches the repository byte for byte.

### 1. User Stories

- **US-1 (Organiser):** As an event organiser, I want to create an event with a fixed seat capacity and open it for registration so that attendees can book seats without overbooking.
- **US-2 (Attendee):** As an attendee, I want to register for an open event — and automatically join a waitlist if it is full — so that I do not lose my place when seats fill up.
- **US-3 (Attendee):** As an attendee, I want to cancel my confirmed registration so that the earliest waitlisted attendee is automatically promoted into my seat.
- **US-4 (Organiser):** As an organiser, I want to cancel an event so that no further registrations are accepted and all active attendees are notified.

### 2. MoSCoW Prioritisation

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

### 3. Use Cases

#### UC-1: Create and Open Event

- **Primary actor:** Organiser
- **Preconditions:** Authenticated with `organiser` API key.
- **Main flow:**
  1. Organiser submits event title and `capacity` (integer >= 1).
  2. Service creates event in `DRAFT` status.
  3. Organiser opens the event; status transitions `DRAFT → OPEN`.
- **Exceptions:**
  - `capacity < 1`: reject with validation error (`422`).
  - Attempting to open a non-`DRAFT` event: reject with conflict (`409`).

#### UC-2: Register for Event / Join Waitlist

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

Notice step 2 runs *before* step 3: `Idempotency-Key` replay must precede duplicate-`email` rejection so legitimate retries never hit `409`.

#### UC-3: Cancel Registration and Auto-Promote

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

#### UC-4: Cancel Event

- **Primary actor:** Organiser
- **Preconditions:** Authenticated with `organiser` API key; event is not already `CANCELLED`.
- **Main flow:**
  1. Transition event status to `CANCELLED`.
  2. Emit `EVENT_CANCELLED` notification.
- **Exceptions:**
  - Event already `CANCELLED` (`409`).

### 4. Non-Functional Requirements (NFRs)

| ID | Category | Requirement | Verification |
|---|---|---|---|
| **NFR-1** | Performance | Single registration and cancellation endpoints target p95 < 200 ms under warm serverless execution (excluding cold start and external webhook latency). | Benchmark / load check |
| **NFR-2** | Idempotency | Duplicate `POST /events/{id}/registrations` requests carrying the same `Idempotency-Key` return the original registration without consuming another seat or re-firing notifications. | Unit, contract, and API tests |
| **NFR-3** | Auditability | Every state transition (`CONFIRMED`, `WAITLISTED`, `PROMOTED`, `CANCELLED`) emits a structured `NotificationEvent` containing event ID, registration ID, timestamp, and event type. | Service observer spy tests |
| **NFR-4** | Authorisation & Security | Protected endpoints require `X-API-Key` verified with constant-time comparison (`hmac.compare_digest`). Organiser-only actions (`POST /events`, `open`, `cancel`) reject attendee keys with `403`. Missing/invalid keys return `401`. All SQL queries are parameterised. | API AppSec tests & code review |

### 5. Traceability Matrix

| Requirement | Use Case | Target Module | Test Suite |
|---|---|---|---|
| US-1 | UC-1 | `services/waitlist_service.py`, `api/app.py` | `test_waitlist_service.py`, `test_api.py` |
| US-2 | UC-2 | `domain/models.py`, `services/waitlist_service.py` | `test_state_machine.py`, `test_waitlist_service.py` |
| US-3 | UC-3 | `domain/strategies.py`, `services/waitlist_service.py` | `test_waitlist_service.py`, `test_repository_contract.py` |
| US-4 | UC-4 | `domain/models.py`, `api/app.py` | `test_waitlist_service.py`, `test_api.py` |
| NFR-2 | UC-2 | `ports/repositories.py`, `adapters/*_repo.py` | `test_repository_contract.py`, `test_api.py` |
| NFR-3 | UC-2..4 | `ports/notifications.py`, `services/waitlist_service.py` | `test_waitlist_service.py` |
| NFR-4 | UC-1..4 | `api/app.py`, `adapters/sqlite_repo.py`, `adapters/postgres_repo.py` | `test_api.py` |

`NFR-1` stays out of the unit-test matrix deliberately — honest traceability never implies `pytest` verified a warm serverless p95 target.

---

## 3.8 Try This

Spend 15–20 minutes tightening one active service in your repository:

> **Try this 1 — Rescue one vague story.** Rewrite one backlog ticket in Connextra format, verify its `so that` clause names a real benefit, run **INVEST**, and attach two `Given`/`When`/`Then` scenarios (happy path plus one sharp edge case).

> **Try this 2 — Fence scope with MoSCoW.** Tag every item in your next milestone **Must**, **Should**, **Could**, or **Won't (this time)**. Trim **Must** items towards 60% of capacity and record at least two tempting **Won't** exclusions in writing.

> **Try this 3 — Write one failure guarantee.** For your riskiest state-changing endpoint, list preconditions, a boundary-level main flow, three exceptions, and one **Postcondition (on failure)** invariant that must hold mid-flight.

> **Try this 4 — Add the four missing NFRs.** Write a four-row table in `docs/specs/` for **latency**, **idempotency**, **auditability**, and **authorisation** — each with a fit criterion and its verification check — and flag every blank cell.

> **Agent Bridge:** These artefacts — `US-1`..`US-4`, the MoSCoW boundary, `UC-1`..`UC-4` with explicit ordering and failure guarantees, `NFR-1`..`NFR-4` with fit criteria, and the traceability matrix — feed directly into **spec-driven development** in Chapter 9. Where a bare prompt leaves a coding agent guessing at duplicate emails, retry keys, `403` checks, and audit records, `docs/specs/event-signup-waitlist.md` hands it sharp task boundaries and acceptance-test oracles that human reviewers and CI gates can verify deterministically before merge.

---

### Sources

[^1]: Suzanne Robertson and James Robertson, *Volere Requirements Specification Template* (Atlantic Systems Guild). [volere.org](https://www.volere.org/templates/volere-requirements-specification-template/).
[^2]: Mike Cohn, *Why the Three-Part User Story Template Works So Well* (credits Rachel Davies and Connextra). [mountaingoatsoftware.com](https://www.mountaingoatsoftware.com/blog/why-the-three-part-user-story-template-works-so-well).
[^3]: Ron Jeffries, *Essential XP: Card, Conversation, Confirmation* (2001). [ronjeffries.com](https://ronjeffries.com/xprog/articles/expcardconversationconfirmation/).
[^4]: Bill Wake, *INVEST in Good Stories, and SMART Tasks* (2003). [xp123.com](https://xp123.com/invest-in-good-stories-and-smart-tasks/).
[^5]: Dan North, "Introducing BDD," *Better Software* (2006). [dannorth.net](https://dannorth.net/introducing-bdd/).
[^6]: Cucumber, *Gherkin Reference*. [cucumber.io](https://cucumber.io/docs/gherkin/reference/).
[^7]: Agile Business Consortium, "MoSCoW Prioritisation," *DSDM Agile Project Framework Handbook* (2014). [agilebusiness.org](https://www.agilebusiness.org/dsdm-project-framework/moscow-prioritisation.html).
[^8]: Alistair Cockburn, *Writing Effective Use Cases* (Addison-Wesley, 2001). [informit.com](https://www.informit.com/store/writing-effective-use-cases-9780201702255).
[^9]: Object Management Group, *OMG Unified Modeling Language (UML)*, v2.5.1, clause 18 (2017). [omg.org](https://www.omg.org/spec/UML/2.5.1).
[^10]: Orlena C. Z. Gotel and Anthony C. W. Finkelstein, "An Analysis of the Requirements Traceability Problem," *IEEE RE'94* (1994), pp. 94–101. [doi.org](https://doi.org/10.1109/ICRE.1994.292398).
