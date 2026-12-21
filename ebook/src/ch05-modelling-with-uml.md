# 5. Modelling with UML

Most engineering teams keep a graveyard of dead diagrams: an immaculate wiki class chart from a departed architect showing twelve abstract factories nobody wrote, or a cropped whiteboard photo where someone scribbled "wait — what if the client retries?" Developers stopped trusting diagrams not because models fail, but because heavyweight diagrams rot faster than code.

Skipping models altogether just moves the guesswork into production. Without a shared view of **structure** (types and dependencies), **state** (legal lifecycle transitions), and **sequence** (side-effect order), bugs hide between files. A cancelled event still accepts registrations. A retried `POST` fires a second notification or a spurious `409 Conflict`. Two concurrent sign-ups read `active_seats = capacity - 1` and oversell the room. Chapter 4 drew the outer walls with C4 views and ADRs. This chapter steps inside using three pragmatic Unified Modelling Language (UML) views — class, state, and sequence diagrams — committed as plain-text Mermaid files right beside your Python code.

---

## 5.1 Pragmatic UML: Blueprint, Not Bureaucracy

Martin Fowler distinguishes three ways teams use UML (Fowler, 2004):

- **Sketch:** rough drawings built to clarify a tricky boundary or explore options, then trimmed or discarded.
- **Blueprint:** concise specifications detailed enough for a developer — or a coding agent — to implement an interface, transition table, or call order without inventing rules.
- **Programming language:** attempting to generate an entire codebase from massive visual models.

That third mode collapses under real delivery pressure. Round-trip XML diagrams cost more to maintain than Python itself and wreck pull-request diffs.

Use a pragmatic hybrid: **sketch freely when thinking; commit plain-text Mermaid blueprints where a rule matters.** Of UML's fourteen diagram types, three earn their keep on backend repositories:

| Diagram | Core question | Failure mode caught | Python analogue |
|---|---|---|---|
| **Class diagram** | Which types, ports, and dependencies exist? | Leaky layers, fat interfaces, misplaced ownership | `dataclass`, `typing.Protocol`, imports |
| **State diagram** | Which lifecycle transitions are legal? | Illegal jumps (`CANCELLED → OPEN`), dead ends | `StrEnum`, transition dicts, guards |
| **Sequence diagram** | In what order do calls and events fire? | Broken idempotency order, double notifications, races | Service methods, HTTP handlers, transactions |

Leave the rest out. Do not draw activity diagrams for plain `if/else` blocks, duplicate every Pydantic field in a class box, or maintain deployment charts that mirror `vercel.json`. Even among the three core diagrams, apply a quick **worth-drawing test** before opening a `.mmd` file:

- **Skip it** for one-off spikes, throwaway prototypes, plain CRUD tables with zero state rules, or private helper refactors contained inside a single module.
- **Draw and commit it** whenever a feature introduces a multi-step lifecycle, accepts retried writes, crosses an external boundary, enforces dependency inversion between modules, or causes repeated misunderstandings in code review.

Draw a diagram when prose needs three paragraphs — or when one missed arrow causes an outage. A lean repository with three accurate, diffable blueprints beats a sprawling wiki with forty stale ones.

---

## 5.2 Class Diagrams: Static Structure and Boundaries

The UML **class diagram** captures static structure: the types in a system, what each holds and promises, and how they connect (OMG, 2017). Because Python favours duck typing and structural subtyping (`typing.Protocol`), keep only the notation that exposes coupling and ownership.

### 5.2.1 Representing a Class or Protocol

A class box has three compartments: **name** on top, **attributes** in the middle, and **operations** at the bottom. A prefix marks **visibility**:

- `+` **public** — the contract callers rely on (the promise).
- `-` **private** — internal state hidden from callers (the secret; `_` in Python).
- `#` **protected** — subclasses only.
- `~` **package** — same package or module.

Write attributes as `visibility name: type` and operations as `visibility name(args): returnType`. For Python `typing.Protocol` interfaces, place the stereotype `<<protocol>>` under the name so readers know immediately no inheritance is involved:

```text
classDiagram
    class Event {
        +str id
        +str title
        +int capacity
        +EventStatus status
        +datetime created_at
    }

    class PromotionStrategy {
        <<protocol>>
        +select_next(waitlisted: Sequence~Registration~) Registration?
    }

    class FifoPromotionStrategy {
        +select_next(waitlisted: Sequence~Registration~) Registration?
    }

    PromotionStrategy <|.. FifoPromotionStrategy
```

Mermaid uses tildes for generics (`Sequence~Registration~`) so angle brackets do not clash with `<<protocol>>`, and appends `?` for optional types (`Registration?` maps to `Registration | None`). Skip trivial `__init__` boilerplate and private helpers unless they clarify wiring (such as `-EventRepository repo` on `WaitlistService`).

### 5.2.2 Relationships: Communicating Coupling

Lines carry the real architectural signal — each shape indicates **how tightly two types couple** and how far a change ripples:

| Relationship | Mermaid | Meaning | Coupling & lifetime |
|---|---|---|---|
| **Association** | `A --> B` | `A` holds a reference to `B` | Long-lived link; directional arrows stop cycles |
| **Aggregation** | `A o-- B` | Whole–part (`has-a`), weak | `B` can outlive or be shared outside `A` |
| **Composition** | `A *-- B` | Whole–part (`owns`), strong | `B`'s lifetime is bound to `A` |
| **Generalisation** | `Parent <\|-- Child` | Inheritance (`is-a`) | Tightest; inherits state and invariants |
| **Realisation** | `Protocol <\|.. Impl` | Contract (`implements`) | Loose; caller sees only the `Protocol` |
| **Dependency** | `A ..> B` | Transient use (param/return) | Weakest; no stored reference |

Two choices trip teams up most often:

**Aggregation versus composition.** Even UML 2.5.1 leaves aggregation loosely defined (OMG, 2017), so avoid debating diamonds for half an hour. Ask two questions instead: *Does deleting the whole destroy the part? Can multiple wholes share one part?* An order owns its line items — deleting the order deletes the rows (**composition**, `*--`). Our waitlist service uses `Event "1" o-- "*" Registration : tracks` because cancelling an event marks status `CANCELLED` rather than purging registration audit records (Chapter 3, NFR-3). If your schema hard-deletes via `ON DELETE CASCADE`, composition is equally honest.

**Generalisation versus realisation.** Textbook OOP leans on base classes (`BaseStrategy`), whereas modern Python services favour **`Protocol` realisation** (`<|..`). Inheritance binds subclasses to parent state, constructors, and helper changes, and risks **Liskov Substitution Principle** violations when a subclass alters preconditions or raises surprise exceptions. By contrast, `PromotionStrategy <|.. FifoPromotionStrategy` shares zero implementation: any class or test fake with a matching `select_next()` method satisfies `mypy` statically — no runtime base class or `@runtime_checkable` overhead needed. Reserve generalisation for true taxonomies (like `DomainError <|-- NotFoundError` in `domain/exceptions.py`), and use `Protocol` realisation at every swappable seam.

One more nuance matters when reading Python class diagrams: **delegation versus inheritance.** Notice the chain on the right side of the live diagram (`NotificationObserver <|.. AdapterNotificationObserver`, `AdapterNotificationObserver --> NotificationAdapter : delegates to`, `NotificationAdapter <|.. WebhookNotificationAdapter`). A newcomer might ask why we did not subclass `WebhookNotificationAdapter` straight from `NotificationObserver`. Separating the two protocols keeps the domain notification contract (`notify`) decoupled from transport delivery (`send`). Tomorrow, a batching observer, a retry wrapper, or a silent test stub can wrap *any* adapter via plain object composition — a design choice that jumps straight off a class diagram in two lines, where code reviews often miss it.

### 5.2.3 Multiplicity: Catching Schema and Null Bugs Early

**Multiplicity** states how many instances participate at each end: `1` (exactly one, never `None`), `0..1` (optional / nullable), `*` or `0..*` (zero or more), and `1..*` (at least one).

Read both ends: `Event "1" o-- "*" Registration : tracks` means one event tracks zero or more registrations, and every registration belongs to exactly one event. That forces two checks before SQL is written: `Registration.event_id` must be non-null (no orphans), and code reading a fresh `DRAFT` event must tolerate an empty list instead of indexing `registrations[0]`. Every `0..1` should map cleanly to `| None` in Python type hints.

### 5.2.4 Reading the Waitlist Domain Class Diagram

![Domain Class Diagram](assets/diagrams/domain-class.svg)

> **Note on diagram evolution:** Git tag **`ch05`** introduced the baseline `diagrams/domain-class.mmd` with `Event`, `Registration`, `EventRepository`, `PromotionStrategy`, `FifoPromotionStrategy`, `NotificationObserver`, and `WaitlistService`. The figure above reflects the **live repository file**, which adds the Step 2 classes (`VipPriorityPromotionStrategy`, `NotificationAdapter`, `AdapterNotificationObserver`, `ConsoleNotificationAdapter`, and `WebhookNotificationAdapter`) built in **Chapter 9** without modifying `WaitlistService`.

Four things jump out immediately:

1. **Plain domain entities (`Event`, `Registration`):** invariants run in `__post_init__` (non-empty title, `capacity >= 1`, normalised email). Note one pragmatic omission: in `examples/waitlist-app/src/waitlist_app/domain/models.py`, `Registration` also holds `seq: int | None = None` for deterministic insertion ordering. Diagrams show the contract; code holds implementation mechanics.
2. **Ports as `<<protocol>>`:** `EventRepository`, `PromotionStrategy`, `NotificationObserver`, and `NotificationAdapter` sit behind protocol stereotypes. Every dashed arrow (`<|..`) points upward towards a port — **dependency inversion** made visible.
3. **Clean orchestrator (`WaitlistService`):** holds private port references (`repo`, `strategy`, `observers`), never concrete databases or HTTP adapters. Any direct arrow from `WaitlistService` to a driver violates Chapter 4's layer rule.
4. **Open-closed proof:** comparing `ch05` against the live diagram shows Chapter 9's VIP and webhook features plugging in purely as new leaf classes while `WaitlistService` stays untouched.

### 5.2.5 Keeping Class Diagrams Lean

Cap each file at roughly **12 boxes**; split larger domains by bounded context. Treat a god class sprouting arrows everywhere as a cohesion warning, not a layout puzzle. And always label arrows with short verbs (`persists via`, `delegates to`, `notifies`) so cold readers understand *why* two boxes connect.

---

## 5.3 State Diagrams in Mermaid: Making Illegal States Impossible

Class diagrams freeze a single instant. They show `status: EventStatus` and `status: RegistrationStatus`, but cannot tell you whether a `CANCELLED` event can reopen or a `CONFIRMED` attendee can fall back to `WAITLISTED`. Scattered across route handlers and SQL updates, those rules drift until one path permits an impossible state. **State diagrams** (Harel, 1987) gather every legal state and transition onto one flat page.

### 5.3.1 Core `stateDiagram-v2` Syntax

Mermaid's `stateDiagram-v2` needs just five constructs:

- **States:** named conditions (`DRAFT`, `OPEN`, `FULL`, `CANCELLED`).
- **Initial pseudostate (`[*]`):** where an object starts. Multiple arrows leaving `[*]` indicate distinct creation outcomes.
- **Terminal pseudostate (`[*]`):** permanent end (`CANCELLED --> [*]`).
- **Transitions (`A --> B: trigger`):** arrows labelled with the call or guard causing the move.
- **Composite blocks (`state "Label" as Id { ... }`):** placing coupled lifecycles side by side without tangling arrows.

```text
stateDiagram-v2
    state "Event Lifecycle" as EventLifecycle {
        [*] --> DRAFT
        DRAFT --> OPEN: open_event()
        DRAFT --> CANCELLED: cancel_event()
        OPEN --> FULL: final seat confirmed
        FULL --> OPEN: seat cancelled (empty waitlist)
        OPEN --> CANCELLED: cancel_event()
        FULL --> CANCELLED: cancel_event()
        CANCELLED --> [*]
    }
```

### 5.3.2 Event and Registration Lifecycles Side by Side

![Event and Registration State Diagram](assets/diagrams/waitlist-state.svg)

Grouping both lifecycles in one file highlights a critical rule: **`Event` and `Registration` are two coupled state machines, not one bloated enum.** Cramming `WAITLISTED` and `PROMOTED` onto `EventStatus` confuses entity responsibilities. Kept separate, each machine stays tiny:

- **`EventStatus`:** starts strictly at `DRAFT`. Organisers can open (`DRAFT --> OPEN`) or cancel (`DRAFT --> CANCELLED`). Filling the final seat moves `OPEN --> FULL`. Cancelling a seat moves `FULL --> OPEN` **only if the waitlist is empty**; promoting a waitlisted attendee keeps the event `FULL`. `CANCELLED` is terminal.
- **`RegistrationStatus`:** skips `DRAFT` and starts directly at `CONFIRMED` (seat open) or `WAITLISTED` (event `FULL`). Only `WAITLISTED` transitions to `PROMOTED`. All three active statuses can move to terminal `CANCELLED`.

Watch how the two machines **couple at the boundary** without merging into one enum:

- Confirming the final seat on a `Registration` (`active_seats + 1 >= capacity`) triggers `Event`: `OPEN --> FULL`.
- Cancelling a `CONFIRMED` or `PROMOTED` registration releases one seat (`holds_seat() == True`). If a waitlisted attendee exists, that attendee moves `WAITLISTED --> PROMOTED` and the `Event` stays `FULL`. Only when the waitlist is empty does `Event` move `FULL --> OPEN`.
- Cancelling a `WAITLISTED` registration never changes `Event.status`, because that record never held a seat.
- Cancelling an `Event` moves `Event` to `CANCELLED`, rejecting future registrations and disabling further waitlist promotions inside `cancel_registration()`.

Keeping those cross-machine rules explicit prevents the most expensive class of waitlist bug: an attendee promoted into a cancelled room, or a `FULL` event that refuses new confirmations even though half the attendees dropped out.

### 5.3.3 From Diagram to Executable Transition Table

Translate every arrow one-for-one into a declarative map in `examples/waitlist-app/src/waitlist_app/domain/models.py`:

```python
ALLOWED_EVENT_TRANSITIONS: dict[EventStatus, frozenset[EventStatus]] = {
    EventStatus.DRAFT: frozenset({EventStatus.OPEN, EventStatus.CANCELLED}),
    EventStatus.OPEN: frozenset({EventStatus.FULL, EventStatus.CANCELLED}),
    EventStatus.FULL: frozenset({EventStatus.OPEN, EventStatus.CANCELLED}),
    EventStatus.CANCELLED: frozenset(),
}

ALLOWED_REGISTRATION_TRANSITIONS: dict[RegistrationStatus, frozenset[RegistrationStatus]] = {
    RegistrationStatus.CONFIRMED: frozenset({RegistrationStatus.CANCELLED}),
    RegistrationStatus.WAITLISTED: frozenset(
        {RegistrationStatus.PROMOTED, RegistrationStatus.CANCELLED}
    ),
    RegistrationStatus.PROMOTED: frozenset({RegistrationStatus.CANCELLED}),
    RegistrationStatus.CANCELLED: frozenset(),
}
```

Both `Event.transition_to()` and `Registration.transition_to()` validate against these maps via `validate_event_transition()` and `validate_registration_transition()`, raising `InvalidStateTransitionError`, which FastAPI maps to HTTP **`409 Conflict`**:

| Attempted transition | Valid? | Domain outcome | HTTP response |
|---|---|---|---|
| `Event: DRAFT → OPEN` | Yes | Publishes event for registration | `200 OK` |
| `Event: DRAFT → FULL` | No | `InvalidStateTransitionError` | `409 Conflict` |
| `Event: CANCELLED → OPEN` | No | `InvalidStateTransitionError` | `409 Conflict` |
| `Registration: WAITLISTED → PROMOTED` | Yes | Claims seat vacated by cancellation | Internal / `200 OK` |
| `Registration: CONFIRMED → PROMOTED` | No | `InvalidStateTransitionError` | `409 Conflict` |
| `Registration: CANCELLED → CANCELLED` | No | `InvalidStateTransitionError` | `409 Conflict` |

That declarative structure buys three guarantees over scattered `if` checks: **default-deny safety** (unlisted jumps and self-transitions fail loudly), **1:1 auditability** (6 event arrows = 6 dictionary targets; 4 registration arrows = 4 targets), and **direct test generation** for valid and forbidden pairs.

### 5.3.4 Four State-Modelling Traps

Check every state diagram against four questions before approving a pull request:

1. **Unreachable states:** can every state be reached from `[*]`? Orphan states signal dead code or missing endpoints.
2. **Dead-end non-terminal states:** does every non-terminal state have a valid exit?
3. **Implicit self-loops:** decide explicitly whether repeating a transition (like cancelling a `CANCELLED` registration) returns `200 OK` or `409 Conflict`. Here `CANCELLED` maps to `frozenset()`, so double-cancellation raises `409`.
4. **Boolean flag explosion:** three flags (`is_open`, `is_full`, `is_cancelled`) yield 8 combinations, half nonsensical. A single `StrEnum` makes illegal combinations unrepresentable.

---

## 5.4 Sequence Diagrams in Mermaid: Ordering, Side Effects, and Races

State diagrams confirm *which* transitions are legal, yet hide **time**. Two ordering questions decide whether a waitlist holds up under retries and load:

1. Does `POST /events/{id}/registrations` check `Idempotency-Key` *before* duplicate-email and capacity rules?
2. On `DELETE /events/{id}/registrations/{r1}`, when does notification delivery fire relative to saving the promotion?

A **sequence diagram** plots time top-to-bottom and collaborators left-to-right so ordering errors leap off the screen.

### 5.4.1 Core `sequenceDiagram` Syntax

Stick to a compact vocabulary:

- `actor` for human callers; `participant` for internal or external services.
- `->>` for synchronous calls; `-->>` for returns.
- `Note over A,B: ...` to mark invariants, locks, or race windows.
- `alt ... else ... end` and `opt ... end` for essential branches (avoid deep nesting).

```text
sequenceDiagram
    actor A1 as Attendee 1
    participant API as FastAPI Route
    participant SVC as WaitlistService
    participant REPO as EventRepository
    participant OBS as NotificationObserver

    A1->>API: POST /events/{id}/registrations (Idempotency-Key: k1)
    API->>SVC: register(event_id, name, email, idempotency_key=k1)
    SVC->>REPO: get_registration_by_idempotency_key(event_id, k1)
    REPO-->>SVC: None
    SVC->>REPO: count_active_seats(event_id)
    REPO-->>SVC: capacity - 1 (last seat)
    SVC->>REPO: save_registration(CONFIRMED)
    SVC->>REPO: save_event(FULL)
    SVC->>OBS: notify(REGISTRATION_CONFIRMED)
    API-->>A1: 201 Created (CONFIRMED)
```

Notice the **lexical alignment**: arrows name actual HTTP routes and Python methods (`get_registration_by_idempotency_key`, `count_active_seats`, `save_registration`, `notify`). Reviewers can check the diagram line-by-line against `waitlist_service.py` without decoding vague labels like "Check Dedup".

When you need to document a critical branch without bloating the main sequence file, draw a short `alt` block focused solely on that contract — for example, idempotent replay versus fresh registration:

```text
sequenceDiagram
    participant API as FastAPI Route
    participant SVC as WaitlistService
    participant REPO as EventRepository

    API->>SVC: register(event_id, ..., idempotency_key=k1)
    SVC->>REPO: get_registration_by_idempotency_key(event_id, k1)
    alt replay found
        REPO-->>SVC: existing Registration
        SVC-->>API: (existing, is_replay=True) -> 200 OK
    else new key
        REPO-->>SVC: None
        Note over SVC,REPO: proceed to status gate, email check & seat count
        SVC-->>API: (created, is_replay=False) -> 201 Created
    end
```

Notice how cleanly that 14-line companion sketch answers the retry question ("does a replay emit a second notification or hit the `409` duplicate-email gate?") without tangling the main sign-up timeline.

### 5.4.2 Walking the Sign-up and Promotion Sequence

![Sign-up and Promotion Sequence Diagram](assets/diagrams/signup-sequence.svg)

Read the diagram top-to-bottom in three beats:

1. **Last-seat sign-up (`A1`):** `POST /events/{id}/registrations` (`Idempotency-Key: k1`) checks the idempotency store first, sees `None`, reads `capacity - 1` active seats, saves `A1` as `CONFIRMED`, transitions the event to `FULL`, emits `REGISTRATION_CONFIRMED`, and returns `201 Created`.
2. **Overflow to waitlist (`A2`):** `A2` arrives with `Idempotency-Key: k2`, sees `active_seats == capacity`, saves as `WAITLISTED`, emits `REGISTRATION_WAITLISTED`, and returns `201 Created`. The event remains `FULL`.
3. **Cancellation-triggered promotion (`A1` cancels):** `DELETE /events/{id}/registrations/{r1}` saves `r1` as `CANCELLED` *first*, fetches waitlisted records (`[A2]`), calls `PromotionStrategy.select_next([A2])`, saves `A2` as `PROMOTED`, emits `REGISTRATION_PROMOTED` for `A2`, emits `REGISTRATION_CANCELLED` for `A1`, and returns `200 OK`.

### 5.4.3 What Sequence Diagrams Reveal Early

Those 39 lines expose three risks that hide inside line-by-line code review:

- **Check-then-act race windows.** Between `count_active_seats()` returning `capacity - 1` and `save_registration(CONFIRMED)`, a concurrent worker serving `A2` can read the same count and oversell the event. Single-threaded unit tests never trigger it; a sequence diagram highlights the gap visually so each backend picks an honest concurrency boundary:
  - *In-memory adapter:* safe only in single-threaded tests (or guarded with a lock if shared across threads).
  - *SQLite adapter:* write transactions (`BEGIN IMMEDIATE`) serialise concurrent writers against the same file.
  - *Managed Postgres adapter (production):* lock the parent `events` row with `SELECT ... FOR UPDATE` inside a transaction — or use serialisable isolation with retry — before counting seats and inserting the registration.
  Chapter 7 covers contract and boundary tests across all three backends.
- **Intentional elision.** `signup-sequence.mmd` omits `get_event()` and `get_active_registration_by_email()` to keep the core lifecycle legible on one screen. Selective omission is healthy — provided you do not mistake a summary diagram for a complete control-flow graph.
- **Notification ordering and blocking.** `save_registration(A2 -> PROMOTED)` commits *before* `notify(REGISTRATION_PROMOTED, A2)` fires — never email someone a seat before persisting it. Notice also that `REGISTRATION_PROMOTED` fires before `REGISTRATION_CANCELLED`, and both run synchronously; a slow or failing webhook stalls or disrupts the request unless isolated (addressed in Chapter 9).

### 5.4.4 Sizing Guardrails

Keep sequence diagrams sharp: cap participants at **8–10** (hard ceiling ~12) and length at **~60 lines**. Split separate workflows (`signup-sequence.mmd`, `cancellation-sequence.mmd`) rather than nesting four `alt` blocks. Put actors on the left, orchestration and persistence in the middle, and external side effects on the far right.

---

## 5.5 Living `.mmd` Workflow and Running-Example Milestone (`ch05`)

Diagrams stored in proprietary tools die when methods are renamed. Plain-text `.mmd` files survive because they share the same Git history, pull-request reviews, and CI checks as Python code.

### 5.5.1 Single-Source Mirrors and Diffable Reviews

Every diagram lives canonically under `diagrams/` and is mirrored byte-for-byte into `examples/waitlist-app/docs/diagrams/`:

```text
diagrams/
├── domain-class.mmd          # Static domain types, protocols & wiring
├── waitlist-state.mmd        # EventStatus & RegistrationStatus lifecycles
└── signup-sequence.mmd       # Last-seat, waitlist & promotion call order
```

Mirroring keeps the companion app self-contained for developers and agents, while `scripts/verify_book.py` and `scripts/check_drift.py` fail CI if copies diverge (normalising CRLF/LF line endings). Changing a state transition produces a three-line `.mmd` diff next to the Python diff — no licences, no blurry PNGs, no stale branches:

```text
diff --git a/diagrams/waitlist-state.mmd b/diagrams/waitlist-state.mmd
@@ -15,3 +15,4 @@ stateDiagram-v2
         WAITLISTED --> PROMOTED: promote_next()
         CONFIRMED --> CANCELLED: cancel_registration()
         WAITLISTED --> CANCELLED: cancel_registration()
+        WAITLISTED --> EXPIRED: expire_waitlist()
```

Compare that reviewable four-line patch with trying to spot one added arrow inside two 400 KB PNG files on GitHub.

> **Snapshot (2026-12): Pre-rendering Mermaid with `mmdc`.** Rather than shipping runtime JavaScript parsers to readers, `scripts/build_book.py` pre-renders `diagrams/*.mmd` using `@mermaid-js/mermaid-cli` (`mmdc`) into vector SVG (HTML/EPUB) and vector PDF (LaTeX). Current `mmdc` fits PDFs tightly by default — do **not** pass legacy `--pdfFit` or `-f` flags. On Linux CI runners using Ubuntu 24.04 AppArmor sandboxing, set `MMDC_PUPPETEER_CONFIG=.github/puppeteer-config.json` so headless Chromium launches cleanly.

### 5.5.2 Running-Example Milestone (`ch05`) Walkthrough

Git tag **`ch05`** commits the three `.mmd` diagrams and their mirrors. Here is how they map line-for-line onto the FastAPI waitlist service:

1. **Lifecycle enforcement and rejection.** `examples/waitlist-app/src/waitlist_app/domain/models.py` enforces `waitlist-state.mmd` via `ALLOWED_EVENT_TRANSITIONS` and `ALLOWED_REGISTRATION_TRANSITIONS`. Illegal moves raise `InvalidStateTransitionError` (`409 Conflict` in `src/waitlist_app/api/app.py`). `tests/test_state_machine.py` verifies all 6 valid event transitions (`DRAFT → OPEN`, `DRAFT → CANCELLED`, `OPEN → FULL`, `OPEN → CANCELLED`, `FULL → OPEN`, `FULL → CANCELLED`), 4 invalid event jumps (`DRAFT → FULL`, `OPEN → DRAFT`, `CANCELLED → OPEN`, `CANCELLED → CANCELLED`), all 4 valid registration transitions (`WAITLISTED → PROMOTED`, `WAITLISTED → CANCELLED`, `CONFIRMED → CANCELLED`, `PROMOTED → CANCELLED`), and 4 invalid registration jumps (`CONFIRMED → WAITLISTED`, `CONFIRMED → PROMOTED`, `CANCELLED → CONFIRMED`, `CANCELLED → CANCELLED`).
2. **Idempotency ordering.** In `WaitlistService.register()` (`src/waitlist_app/services/waitlist_service.py`), checks run in strict order: `get_event()` (`404` if missing) → `get_registration_by_idempotency_key()` **first** (returns `(existing, True)` and HTTP `200 OK` with zero extra writes or notifications, even if the event has since filled or cancelled) → event-status gate (`OPEN` or `FULL`, else `409`) → duplicate active email check (`409`) → capacity comparison (`CONFIRMED` vs. `WAITLISTED`).
3. **Last-seat registration.** When a `CONFIRMED` save hits `active_seats + 1 >= event.capacity`, `register()` transitions the event to `FULL`, saves it, and then emits `REGISTRATION_CONFIRMED`.
4. **Cancellation-triggered promotion.** `cancel_registration()` captures `held_seat = registration.holds_seat()` *before* mutating status, saves the departing record as `CANCELLED`, and — if `held_seat` and the event is not `CANCELLED` — queries `list_waitlisted_registrations(event_id)` and calls `self._strategy.select_next()`. A promoted candidate transitions to `PROMOTED`, saves, and emits `REGISTRATION_PROMOTED` (keeping the event `FULL`); an empty waitlist returns a `FULL` event to `OPEN`. Finally, `REGISTRATION_CANCELLED` emits.

| Artefact path | Milestone role | Verified against |
|---|---|---|
| `docs/diagrams/domain-class.mmd` | Entities, `Protocol` ports, service wiring | `models.py`, `ports/*.py`, `strategies.py` |
| `docs/diagrams/waitlist-state.mmd` | Event & registration lifecycle rules | `ALLOWED_*_TRANSITIONS`, `test_state_machine.py` |
| `docs/diagrams/signup-sequence.mmd` | Last-seat, waitlist & promotion order | `WaitlistService.register()`, `cancel_registration()` |

Those three files feed directly into Chapter 6's design patterns, Chapter 7's contract and boundary tests, and Chapter 9's automated drift checks. Notice one deliberate honesty check before moving on: `EventRepository` requires monotonic `seq` ordering so `FifoPromotionStrategy` and `VipPriorityPromotionStrategy` break ties deterministically rather than trusting coarse UTC timestamps. Diagrams capture structural and ordering contracts clearly, while storage subtleties like `seq` live in docstrings and repository contract tests — never cram every database index into a UML box.

---

## 5.6 Try This

Spend 15–20 minutes on an active repository:

> **Try this 1 — Sketch a protocol-first class diagram.**
> Create `docs/diagrams/domain-class.mmd` with at most 10 boxes: core entities, `<<protocol>>` seams, and your main service. Label every arrow with a two-word verb and add multiplicities (`1`, `0..1`, `*`). Delete getters and helper fields that hide coupling. *Done when:* a teammate can trace every layer boundary without opening `src/`.

> **Try this 2 — Turn one status field into a `stateDiagram-v2`.**
> Draw your messiest entity's lifecycle in `docs/diagrams/lifecycle.mmd`. Hunt for unreachable states, missing terminal states, and illegal backward jumps. Compare against your `if` checks and fix any undocumented path. *Done when:* the arrow count matches your allowed-transition table one-for-one.

> **Try this 3 — Trace one retry-sensitive sequence diagram.**
> Pick a write endpoint handling retries or external calls. Write a 30–50-line `sequenceDiagram` naming real methods and HTTP status codes. Add a `Note` flagging any read-then-write gap where concurrent callers could collide. *Done when:* every side effect appears after its commit and every retry path is unambiguous.

> **Try this 4 — Review a plain-text `.mmd` diff.**
> On your next PR changing a boundary or transition, update the `.mmd` file in the same commit. Read the raw Git diff before rendering. *Done when:* the text diff reads clearly enough to catch a nuance code alone would have obscured.

---

> **Agent Bridge:** Plain-text `.mmd` files double as **machine-readable context** that fits cleanly inside a coding agent's prompt window. In **Chapter 9**, `domain-class.mmd` shows an agent exactly which `Protocol` seams exist so it extends `PromotionStrategy` or `NotificationAdapter` without editing `WaitlistService`; `waitlist-state.mmd` stops it from inventing stray states or bypassing `CANCELLED` guards; and `signup-sequence.mmd` locks down idempotency checks and notification ordering before code generation starts. Crucially, **`scripts/check_drift.py`** parses your live Python AST in CI and fails the build whenever an enum member, `Protocol` method, or mirrored `.mmd` file drifts out of sync.

---

### Sources

- Fowler, M. (2004). *UML Distilled: A Brief Guide to the Standard Object Modeling Language* (3rd ed.). Addison-Wesley.
- Harel, D. (1987). "Statecharts: A Visual Formalism for Complex Systems." *Science of Computer Programming* 8(3), 231–274.
- Mermaid Documentation. *Class, State, and Sequence Diagram Syntax*. [mermaid.js.org](https://mermaid.js.org/intro/).
- Object Management Group (OMG) (2017). *Unified Modeling Language (UML) Version 2.5.1*. [omg.org/spec/UML/2.5.1](https://www.omg.org/spec/UML/2.5.1/).
