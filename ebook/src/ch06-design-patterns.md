# 6. Design Patterns

You inherit a small FastAPI service that books workshop seats and persists records in SQLite. Six months later, traffic climbs, deployment moves to a serverless platform where local disk vanishes between invocations, product asks for priority waitlist rules, and compliance wants outbound webhooks. When SQL strings, HTTP status codes, and waitlist rules live together inside route handlers, every request forces a rewrite across half the repository. Yet the opposite failure is just as common: a 300-line prototype buried under six abstract base classes, empty pass-through layers, and a plug-in registry for a single backend.

Both mistakes treat patterns as dogma instead of trade-offs. A **pattern** is a named, reusable shape for a recurring structural problem, paired with the price you pay to adopt it. When four mild-mannered object-oriented researchers (Erich Gamma, Richard Helm, Ralph Johnson, and John Vlissides) published *Design Patterns* in 1994, they somehow ended up nicknamed the **Gang of Four** after a 1970s political faction. Their 23 patterns gave engineers a shared vocabulary — and, by the early 2000s, accidentally unleashed *Pattern Fever*. Java codebases blossomed with class names like `AbstractSingletonProxyFactoryBean` written mostly to prove someone had finished reading the book (the Spring Framework famously made that exact name real). Treat the catalogue as a pocket guide rather than a trophy shelf: reach for a pattern only when the pain it solves actually shows up.

This chapter operates at two altitudes: **architectural patterns** (Section 6.1) shape systems and network boundaries, while **design patterns** (Section 6.2) shape Python modules behind lightweight `typing.Protocol` seams. Never confuse levels — REST governs the HTTP contract, while Strategy governs an algorithm swap inside one process.

---

## 6.1 Architectural Patterns

Architectural patterns settle where code lives, which way dependencies point, and how processes share state. Real web services combine several at once, each governing a different seam.

### 6.1.1 The Layered Pattern

Almost every business backend organises code into horizontal **layers** by abstraction level. High-level policy talks in user workflows; low-level mechanism talks in SQL, sockets, and files. Layering enforces one rule: **dependencies point downward only**.

A typical Python service uses four layers:

- **Presentation** — HTTP routes, CLI commands, request/response schemas, authentication, and error mapping.
- **Application (service)** — use-case orchestration, transactions, and notification emission.
- **Domain** — entities, invariants, state transitions, and pure business rules without framework imports.
- **Infrastructure (adapters)** — database drivers, outbound HTTP clients, loggers, and SDK wrappers.

**Strict versus relaxed.** **Strict layering** allows calls only to the layer directly beneath. It maximises isolation but charges a **pass-through tax**: adding one optional field (say, a `badge_note` on a registration) can force edits across four files — request schema, service signature, domain model, and repository query — where the middle two layers merely forward the value untouched. **Relaxed layering** allows skipping downward to skip boilerplate, yet shortcuts harden quickly into habits: a route handler that imports `sqlite3` "just for one quick dashboard count" bypasses transaction boundaries, authentication assumptions, and error translation all at once.

A practical rule avoids both extremes: **enforce strictness across I/O boundaries** (never let presentation or domain import database drivers or HTTP clients directly), and **stay pragmatic inside pure in-process layers** where a pass-through method adds zero transformation or validation.

**Trade-offs.** You buy **substitutability** (swap SQLite for Postgres or an in-memory fake without editing domain rules), **separation of concerns**, and a shared mental model — new engineers immediately know where code belongs. You pay **indirection** and tiny call overhead, usually microseconds next to network and database I/O. Flatten layers deliberately only inside measured hot loops such as tight parsing or numerical kernels. Remember too that layering says nothing about deployment topology: a layered monolith is still one deployable unit.

### 6.1.2 Shared Data and the Observer Pattern

Two compact building blocks recur inside larger architectures.

**Shared data.** When several components read and write the same record, duplicating copies breeds synchronisation bugs. The **shared-data pattern** places one authoritative store (typically a relational database) at the hub so accessors coordinate through it instead of calling each other. You gain consistency and centralised constraints, but the store becomes a **coupling magnet** and **bottleneck**: a breaking schema change can ripple into every consumer. Section 6.2.3 wraps that hub behind a Repository seam.

**Observer.** Suppose promoting a waitlisted attendee must trigger an audit log, a signed webhook, and a metrics counter. Having the core service import each destination directly reverses the dependency: core logic now depends on peripheral reactions.

The **observer pattern** inverts that arrow. The **subject** holds subscribers matching a uniform contract and notifies them on change without knowing concrete types. In Python 3.12, `typing.Protocol` expresses it:

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class StatusChange:
    appointment_id: str
    new_status: str


class StatusObserver(Protocol):
    def update(self, change: StatusChange) -> None: ...


class Appointment:
    def __init__(self, appointment_id: str, status: str = "booked") -> None:
        self.id = appointment_id
        self.status = status
        self._observers: list[StatusObserver] = []

    def subscribe(self, observer: StatusObserver) -> None:
        self._observers.append(observer)

    def set_status(self, new_status: str) -> None:
        self.status = new_status
        change = StatusChange(self.id, new_status)
        for observer in self._observers:
            observer.update(change)


class WaitingRoomDisplay:
    def update(self, change: StatusChange) -> None:
        print(f"display: {change.appointment_id} is now {change.new_status}")
```

`Appointment` never names `WaitingRoomDisplay`. Any object exposing an `update(change)` method satisfies `StatusObserver`. Across processes, this scales into **publish-subscribe (pub/sub)**: publishers emit events to named broker topics while subscribers consume independently without sharing a process or runtime window. At network scale, brokers normally guarantee *at-least-once* delivery, so subscribers must be written to handle duplicate events safely.

**Trade-offs.** You gain **loose coupling** and **open-ended extensibility** — registering a new audit logger or webhook emitter leaves the subject untouched. You pay **traceability**: reading `set_status()` no longer reveals every side effect, because reactions are wired at runtime elsewhere. Three classic bugs follow:

- **Notification ordering:** observers that quietly assume listener A runs before listener B break when registration order changes.
- **Cascades and cycles:** observer A mutates the subject, triggering observer B, which mutates the subject again in an infinite loop.
- **Lapsed listeners:** short-lived subscribers that register on a long-lived subject and forget to unsubscribe pin objects in memory forever. Pair `subscribe()` with an explicit `unsubscribe()` (or scoped lifetime) whenever observers are created dynamically.

Use Observer for open-ended reactions or environment-specific hooks; use plain sequential calls when the reactions are fixed and must execute in a guaranteed order.

### 6.1.3 Model-View-Controller and Modern API Frameworks

Interactive software juggles three concerns changing on separate schedules: **data and rules**, **presentation**, and **input handling**. **Model-View-Controller (MVC)** separates them:

- The **model** owns state, invariants, and rules, free of UI imports.
- The **view** renders the model (HTML, chart, or JSON).
- The **controller** translates clicks or HTTP requests into operations on the model.

**Keep views simple (the humble-view rule).** Rendering layers and HTTP handlers are slow and brittle to test. Push every conditional rule out of the view into pure, unit-testable functions:

```python
from datetime import date


# Fat view: rule trapped inside rendering logic.
def render_invoice(name: str, sent_on: date, paid: bool, today: date) -> str:
    label = f"{name} — OVERDUE" if (not paid and (today - sent_on).days > 30) else name
    return label


# Humble view: rule extracted for direct unit testing.
def is_overdue(sent_on: date, paid: bool, today: date) -> bool:
    return not paid and (today - sent_on).days > 30
```

Now `assert is_overdue(date(2026, 6, 1), False, date(2026, 7, 2))` checks the boundary in one line without templates or browsers.

**Modern framework mapping.** Names shift across ecosystems (including close cousins **MVP**, Model-View-Presenter, and **MVVM**, Model-View-ViewModel, which insert a dedicated formatting object between model and view), yet the core rule endures: *the model never depends on the view*.

| Style | Model | Controller | View |
| --- | --- | --- | --- |
| **FastAPI / JSON APIs** | Domain & services | Route handlers + Pydantic inputs | Pydantic response schemas (JSON) |
| **Django (MTV)** | Models + domain code | Django "views" | Templates |
| **Rails** | Active Record models | Controllers | ERB templates |
| **SPA frontend** | Client store / API model | Event handlers / actions | Declarative components |

In FastAPI, guard against **fat controllers** that parse JSON, check authorisation, run SQL, enforce capacity rules, and format errors inside one 90-line route function. That structure forces every business-rule test to spin up an HTTP test client and database fixture. Keep handlers thin — parse and validate input via Pydantic, delegate straight to an application service, let exception handlers map domain errors to HTTP status codes, and return a typed response schema:

```python
from fastapi import FastAPI, status

app = FastAPI()


@app.post("/events/{event_id}/open", status_code=status.HTTP_200_OK)
def open_event(event_id: str, svc: WaitlistService) -> EventResponse:
    event = svc.open_event(event_id)
    return EventResponse.from_domain(event, svc.count_active_seats(event.id))
```

*(In production FastAPI apps, inject `svc` via `Depends(...)` or closure capture inside `create_app()`, as `examples/waitlist-app/` does.)* The handler makes zero domain decisions — it owns only HTTP routing, status selection, and schema translation.

### 6.1.4 Client-Server, Test Servers, and Brokers

Across machines, **client-server** assigns one role (the **server**) to own authoritative state and enforce security and consistency. Many **clients** send requests over a published **protocol**. Your key dial is client thickness: **thin clients** centralise rules and upgrades but require connectivity; **thick clients** work offline and offload servers but complicate version skew and synchronisation. Servers gain central control yet become **bottlenecks** and **single points of failure**, solved in production by stateless replication behind load balancers.

**Deploying test servers.** Because clients depend only on the protocol, tests can point at local **test servers** (stubs or fakes). Real upstream APIs are slow, flaky, billed per request, and almost impossible to coax into returning `500` errors, rate limits, malformed JSON, or three-second timeouts on demand. Pointing a client at a loopback stub exercises fallback and retry logic deterministically in milliseconds. Remember the fidelity trade-off: fakes validate only the assumptions you *remembered* to encode. If the real API changes a field name or switches an error body shape, your stub keeps passing green while production fails. Pair fast stub-based tests with a small layer of real integration tests (Chapter 7). Also inspect Python standard-library HTTP defaults explicitly — set timeouts and disable unexpected redirect following so stub tests do not mask SSRF vulnerabilities (Chapter 7).

**Brokers.** Plain client-server assumes every client knows *which* server to call and *where* it lives. When dozens of services scale up, scale down, or relocate, hard-coded hostnames create a brittle web of point-to-point dependencies. A **broker** sits between clients and servers to locate targets, route traffic, balance load, and centralise cross-cutting concerns such as retries, TLS termination, rate limits, and observability. API gateways, reverse proxies, service meshes, and message brokers all fit here. You buy **location transparency** and independent deploys; you pay an extra network hop, operational complexity, and **risk concentration** — the broker itself must be redundant, or it becomes the outage point for the entire fleet.

### 6.1.5 RESTful APIs

**REST** (Representational State Transfer) gives client-server calls a uniform HTTP grammar instead of bespoke RPC names like `/makeBookingV2`. Four rules carry it:

1. **Resources as noun URIs:** `/events`, `/events/ev-42`, `/events/ev-42/registrations/reg-9`.
2. **Standard HTTP verbs:** `GET` reads safely, `POST` creates, `PUT` replaces in full, `PATCH` updates partially, `DELETE` removes or cancels.
3. **Representations:** clients exchange JSON representations, never raw database rows, letting schemas evolve independently.
4. **Statelessness:** each request carries its own credentials and parameters; zero per-client session state lives in server memory.

Map domain outcomes consistently to **HTTP status codes** instead of returning `200 OK` with an error body:

| Status | Meaning | Typical trigger |
| --- | --- | --- |
| `200 OK` | Succeeded | Read, update, cancel, or idempotent replay |
| `201 Created` | Created | `POST` inserting a new resource |
| `401 Unauthorized` | Unauthenticated | Missing or invalid API key / token |
| `403 Forbidden` | Denied | Authenticated caller lacks required role |
| `404 Not Found` | Missing | Unknown event or registration ID |
| `409 Conflict` | State conflict | Duplicate active email or illegal transition |
| `422 Unprocessable Entity` | Validation error | Bad capacity, blank title, malformed email |
| `500 Internal Server Error` | Server fault | Unhandled bug or infrastructure outage |

**`POST`, `PUT`, `PATCH`, and idempotency.** Engineers routinely mix up the three writing verbs. Two questions settle the choice:

1. *Who chooses the new resource's URI?* Use **`POST`** when the **server** assigns the name (`POST /events/ev-42/registrations` creates a fresh registration ID). Use **`PUT`** when the **client** already knows the URI and wants to create or wholly replace what lives there.
2. *Full replacement or partial edit?* Use **`PUT`** to replace the entire representation, and **`PATCH`** to alter only the supplied fields (`{"status": "arrived"}`).

Networks drop packets and clients retry writes after timeouts. An operation is **idempotent** when executing it once or five times leaves the server in the identical final state. `GET`, `PUT`, and `DELETE` are idempotent by contract. `POST` is *not*: retrying `POST /events/ev-42/registrations` after a dropped response can double-book a seat or surface a confusing duplicate-email error. `PATCH` depends on payload semantics (`{"status": "arrived"}` is idempotent; `{"increment": 1}` is not).

Protect critical `POST` endpoints with a client-supplied **`Idempotency-Key` header**. Persist that key alongside the created record under a unique constraint (for example, `(event_id, idempotency_key)`). When a retry arrives carrying the same key, look up the existing record and return it directly with `200 OK` instead of inserting a duplicate. Make sure your team also defines the conflict policy if a client accidentally reuses an old key with a completely different request body.

**Trade-offs.** REST yields interoperability, caching, proxy compatibility, and OpenAPI ergonomics, but chafes on non-noun actions (`/events/{id}/open`) and batch operations, and can feel chatty on mobile networks unless you expose focused summary endpoints.

### Architectural Patterns at a Glance

| Pattern | Core problem | Key trade-off |
| --- | --- | --- |
| **Layered** | Separate policy from mechanism | Isolation vs pass-through tax |
| **Shared data** | Single source of truth | Consistency vs schema coupling |
| **Observer / pub-sub** | Decoupled reactions to change | Extensibility vs hidden flow |
| **MVC** | Independent rules, input, and UI | Testability vs extra structure |
| **Client-server** | Shared remote resource | Central control vs single failure point |
| **Broker** | Dynamic service routing | Transparency vs extra hop |
| **RESTful API** | Uniform HTTP interface | Interoperability vs awkward verbs |

---

## 6.2 Python-First Design Patterns with `typing.Protocol`

Once architectural patterns draw the big walls, **design patterns** shape seams inside your Python modules. Classic textbooks reached for deep inheritance hierarchies (`AbstractRepository` → `BaseSqlRepository` → `SqliteRepository`) modelled on 1990s Java. Python 3.12 does not need that weight.

### Why `typing.Protocol` Beats Heavy Inheritance

`typing.Protocol` gives Python **structural typing** — static duck typing enforced by `mypy` and Pyright. Any class implementing the declared methods satisfies the contract automatically, **with zero subclassing**:

- **No import coupling.** Adapters and fakes need not import an abstract base class.
- **Minimal boilerplate.** Skip `ABC`, `@abstractmethod`, and rigid `__init__` chains.
- **Trivial test doubles.** A five-line spy class inside a `pytest` file passes full static checking.
- **Composition over inheritance.** Swap behaviour by injecting collaborators rather than multiplying subclasses.

For a single-method seam with no state, a `Callable` alias is often leaner than a `Protocol`: `DiscountFn = Callable[[int], int]`. Use `Protocol` when named methods, docstrings, or multiple cohesive operations clarify the contract. Avoid reaching for `@runtime_checkable` by default — runtime `isinstance()` checks against a `Protocol` verify only that method names exist, not their parameter or return types. Let `mypy` or Pyright enforce the contract statically before code ships.

> **Principle.** Place every `Protocol` in the layer that *needs* the capability (`ports/` or `domain/`), never in the adapter. Dependencies then point inward towards policy, not outward towards drivers.

### 6.2.1 Strategy

**Problem.** A workflow step (discount pricing, waitlist promotion, retry backoff) varies by tier or configuration. Embedding `if/elif` chains inside core orchestration forces policy edits to touch critical workflow code.

**Python shape.** Put the varying rule behind a `Protocol` (or `Callable`) and inject it:

```python
from __future__ import annotations

from typing import Protocol


class DiscountPolicy(Protocol):
    def calculate(self, subtotal_pence: int) -> int: ...


class NoDiscount:
    def calculate(self, subtotal_pence: int) -> int:
        return subtotal_pence


class FlatPercentageDiscount:
    def __init__(self, percent: int) -> None:
        self._percent = percent

    def calculate(self, subtotal_pence: int) -> int:
        return subtotal_pence - (subtotal_pence * self._percent // 100)


def checkout_total(subtotal_pence: int, policy: DiscountPolicy) -> int:
    return policy.calculate(subtotal_pence)
```

Each policy tests purely with zero mocks or databases. In Python, a stateless strategy can be as small as a plain function matching `Callable[[int], int]`:

```python
from collections.abc import Callable

DiscountFn = Callable[[int], int]


def no_discount(subtotal_pence: int) -> int:
    return subtotal_pence
```

Reach for classes when a strategy holds configuration (like `percent` above) or benefits from explicit naming in class diagrams and logs.

**Pays off:** two or more real variants, or runtime switching via configuration or tenant flag. **Premature:** one unchanging formula — write a plain function until a second rule arrives.

### 6.2.2 Factory (and the Composition Root)

**Problem.** Calling `SQLiteEventRepository("waitlist.sqlite3")` or reading `os.getenv()` across modules scatters wiring logic and risks mismatched configurations across environments.

**Python shape.** Gather construction inside one **factory** module acting as the **composition root**. Only that module imports concrete adapters and reads environment variables; everything else accepts pre-built collaborators via constructors:

```python
from __future__ import annotations

import os


def create_discount_policy() -> DiscountPolicy:
    mode = os.getenv("DISCOUNT_MODE", "none").strip().lower()
    if mode == "none":
        return NoDiscount()
    if mode == "launch":
        return FlatPercentageDiscount(percent=15)
    raise ValueError(f"Unsupported DISCOUNT_MODE '{mode}'.")
```

Fail loudly with `ValueError` on unknown values instead of quietly falling back in production. Separating *wiring* from *use* also transforms your test suite: instead of monkeypatching environment variables globally, tests simply construct `WaitlistService(repository=InMemoryEventRepository())` directly in parallel with zero cross-test state leaks.

**Pays off:** multiple deployment environments (local, CI, production) or clean test overrides. **Premature:** abstract-factory class trees or YAML plug-in loaders for three concrete options.

### 6.2.3 Repository

**Problem.** Raw SQL or ORM queries inside services leak storage mechanics into business rules, slowing unit tests and hiding backend quirks such as case sensitivity or sequence ordering.

**Python shape.** Define a `Protocol` using domain objects (`Event`, `Registration`) and domain queries (`count_active_seats`, `list_waitlisted_registrations`). Implement an in-memory adapter for fast tests plus SQL adapters in `adapters/`. Verify all adapters against one **parametrised contract test suite** so fakes cannot diverge from real SQL. Watch out for subtle **abstraction leaks**: never return live ORM objects with lazy-loaded relationships or let raw driver exceptions (`sqlite3.IntegrityError`, `psycopg.errors.UniqueViolation`) escape into services. Convert backend errors into domain exceptions inside the adapter so callers stay storage-agnostic.

**Pays off:** rich domain invariants, fast DB-free tests, or interchangeable storage engines. **Premature:** complex read-only reporting joins — let focused SQL query functions handle analytics directly.

### 6.2.4 Adapter

**Problem.** Third-party SDKs, webhooks, and legacy APIs expose incompatible signatures, vendor exceptions, and retry quirks. Importing them into services welds business logic to vendor churn.

**Python shape.** Declare a tiny outbound `Protocol` in your own vocabulary, then wrap the external client inside an **Adapter** that translates payloads, normalises failures, and enforces edge guards (timeouts, signing, redaction):

```python
from __future__ import annotations

from typing import Protocol


class AlertSink(Protocol):
    def send(self, message: str) -> None: ...


class LegacyMailer:
    def dispatch_raw(self, recipient: str, subject: str, body: str) -> bool:
        return True


class LegacyMailerAdapter:
    def __init__(self, mailer: LegacyMailer, ops_email: str) -> None:
        self._mailer = mailer
        self._ops_email = ops_email

    def send(self, message: str) -> None:
        self._mailer.dispatch_raw(self._ops_email, "Service alert", message)
```

Notice that `LegacyMailerAdapter` also acts as an **anti-corruption layer**: vendor parameter names, return conventions, and failure handling stop at the boundary rather than bleeding across domain modules.

**Pays off:** any external network call, paid API, or awkward SDK you need to swap, stub, or harden with timeouts, signing, and redaction. **Premature:** wrapping Python stdlib utilities (`json`, `pathlib`, `datetime`) or stable internal dataclasses.

---

## 6.3 Running-Example Milestone (`ch06`): Inside `examples/waitlist-app/`

The companion service (`examples/waitlist-app/`) combines **layered architecture**, **client-server REST**, **Observer**, **Repository**, **Strategy**, **Adapter**, and **Factory** in a compact, readable codebase.

![Container Architecture for the Waitlist Service](assets/diagrams/c4-containers.svg)

Every external dependency and variable rule sits behind a narrow `Protocol` owned by the core:

![Domain and Port Class Diagram](assets/diagrams/domain-class.svg)

### Repository Seam and Three Persistence Adapters

In `src/waitlist_app/ports/repositories.py`, `EventRepository` speaks strictly in domain objects (`Event`, `Registration`) with zero SQL types:

```python
{{#include ../../examples/waitlist-app/src/waitlist_app/ports/repositories.py:event_repository_port}}
```

Three classes satisfy `EventRepository` structurally without inheriting from it:

- **`InMemoryEventRepository`** (`adapters/memory_repo.py`) keeps dictionaries in RAM, assigns monotonic `_next_seq` values, and uses `deepcopy()` on writes and reads so callers cannot mutate stored records in place.
- **`SQLiteEventRepository`** (`adapters/sqlite_repo.py`) uses stdlib `sqlite3` with parametrised SQL, `PRAGMA foreign_keys = ON`, unique constraints on `(event_id, id)` and `(event_id, idempotency_key)`, and `AUTOINCREMENT` `seq`.
- **`PostgresEventRepository`** (`adapters/postgres_repo.py`) powers production. SQLite fails on **Vercel's ephemeral filesystem** because local disk resets across cold starts and separate serverless instances. Moving production to managed Postgres guarantees durability without touching domain or service code. Crucially, `__init__` runs a **lazy `import psycopg`** inside the constructor so local developers and CI never need the optional `postgres` driver installed.

> **Snapshot (2026-12): Serverless persistence and optional extras.** Managed serverless Python runtimes execute on stateless compute with ephemeral local disks, so durable state belongs in external storage such as Postgres. Keeping `import psycopg` lazy inside `PostgresEventRepository.__init__` keeps default installs lean while enabling `STORAGE_BACKEND=postgres` in production.

In `tests/test_repository_contract.py`, a parametrised `pytest` fixture runs identical assertions — saves, status updates, idempotency keys, case-insensitive emails, active-seat counts, and monotonic `seq` ordering — against both memory and SQLite adapters. Notice why that test matters: if someone changes `SQLiteEventRepository` to order waitlisted rows by `created_at` instead of `seq`, or accidentally drops `.strip().lower()` on email lookups, the contract suite fails immediately before behavioural drift reaches production.

### Strategy Seam for Promotion

When a confirmed seat opens, `WaitlistService` delegates selection to `PromotionStrategy` in `src/waitlist_app/domain/strategies.py`:

```python
{{#include ../../examples/waitlist-app/src/waitlist_app/domain/strategies.py:promotion_strategy}}
```

`FifoPromotionStrategy` breaks ties deterministically using `(seq, created_at, id)` so promotion order stays identical across memory, SQLite, and Postgres even inside the same clock tick. Later, adding `VipPriorityPromotionStrategy` plugs straight into this seam without editing `WaitlistService`.

### Observer Meets Adapter for Notifications

`WaitlistService` emits immutable `NotificationEvent` records to an injected `list[NotificationObserver]`. In `ports/notifications.py`, two tiny `Protocol`s split subscription from transport: `NotificationObserver.notify(event)` and `NotificationAdapter.send(event)`.

In `adapters/notifications.py`, **`AdapterNotificationObserver`** accepts any `NotificationAdapter` and forwards `notify(event)` to `self._adapter.send(event)`. It pairs with **`ConsoleNotificationAdapter`** (structured stdout logging for local and serverless runs) and **`InMemoryNotificationSpy`** (recording emitted events in tests). Keeping `NotificationObserver` separate from `NotificationAdapter` is a subtle but practical payoff: test doubles like `InMemoryNotificationSpy` implement `notify()` directly without pretending to be network transports, while adding a signed outbound webhook transport later (`WebhookNotificationAdapter`) simply registers one more `AdapterNotificationObserver` in the factory. Neither change touches `WaitlistService`.

### Wiring in `factory.py`

`src/waitlist_app/factory.py` serves as the single composition root — the *only* module importing concrete storage adapters, notification transports, and `os.getenv()`:

- `create_repository()` selects `memory`, `sqlite`, or `postgres` from `STORAGE_BACKEND`, passes `SQLITE_PATH` or `DATABASE_URL`, and raises `ValueError` on unsupported values.
- `create_promotion_strategy()` selects `fifo` or `vip` from `PROMOTION_STRATEGY`, failing loudly on typos.
- `create_observers()` always registers `AdapterNotificationObserver(ConsoleNotificationAdapter())` and appends a webhook observer whenever `WEBHOOK_URL` is configured.
- `create_waitlist_service()` assembles all three collaborators into `WaitlistService`.

Because `WaitlistService` itself knows nothing about environment variables and accepts optional defaults (`FifoPromotionStrategy()` and `[]`), unit tests construct it in two lines with an in-memory repository and spy observer — fast, deterministic, and isolated from host configuration.

### Thin Controllers and REST Routes in `api/app.py`

`create_app(service: WaitlistService | None = None)` accepts an injected service for tests or calls `create_waitlist_service()` in production. Handlers enforce roles, delegate to `WaitlistService`, rely on exception handlers for `401`/`403`/`404`/`409`/`422`, and return Pydantic schemas:

| Method & URI | Role | Outcome & status codes |
| --- | --- | --- |
| `GET /health` | Public | Liveness check (`200`) |
| `POST /events` | Organiser | Create draft event (`201`) |
| `GET /events/{event_id}` | Authenticated | Fetch event + `active_seats` (`200`, `404`) |
| `POST /events/{event_id}/open` | Organiser | Open draft event (`200`, `404`, `409`) |
| `POST /events/{event_id}/cancel` | Organiser | Cancel event (`200`, `404`, `409`) |
| `POST /events/{event_id}/registrations` | Authenticated | Register with `Idempotency-Key` (`201` create, `200` replay, `409` conflict) |
| `DELETE /events/{event_id}/registrations/{registration_id}` | Authenticated | Cancel and promote next attendee (`200`, `404`, `409`) |

Replaying `POST /events/{event_id}/registrations` with the same `Idempotency-Key` returns `200 OK` with the original registration rather than double-booking.

---

## 6.4 When Not to Use a Pattern

Every pattern adds a concept readers must hold in memory. Skip them when they do not pay rent:

- **Single-implementation `Protocol` with no I/O boundary.** Wait for a second real variant or an external dependency you must fake.
- **Pass-through layering.** If four layers forward a field without validating or transforming it, collapse one layer.
- **Dynamic plug-in registries.** Prefer a plain `if/elif` factory until external teams load plug-ins at runtime.
- **Observer chains for fixed steps.** If step A must always precede step B and step C, call them sequentially so stack traces stay readable.
- **Strategy around a constant.** Pass a numeric parameter instead of three single-line classes.
- **Entity repositories for analytics.** Use focused parametrised SQL for multi-table reporting aggregations.

Make likely changes cheap, and refuse to pay standing complexity for hypothetical ones.

---

## 6.5 Try This

> **Try this (15 minutes) — Audit your dependency direction.**
> Open one service or domain module and highlight every database driver, HTTP framework, or vendor SDK import. Move *one* external call behind a narrow `typing.Protocol` owned by the service, and inject the concrete adapter from your entry point or factory.

> **Try this (10 minutes) — Rescue a trapped business rule.**
> Inspect your longest route handler or view. Extract one business `if`/`else` rule into a pure, framework-free domain function and write a two-line unit test pinning its boundary case.

> **Try this (15 minutes) — Add one seam, delete one abstraction.**
> Replace one hardcoded `if/elif` selecting between real variants with a `Protocol` or `Callable`. Balance the ledger by inlining one single-implementation interface or empty pass-through wrapper.

> **Try this (15 minutes) — Check write endpoints for retry safety.**
> List every `POST`, `PUT`, and `PATCH` route in your API. Assume a client retries immediately after commit. Flag routes that duplicate data or return confusing conflicts, and design an `Idempotency-Key` check backed by a unique database constraint for the riskiest `POST`.

> **Agent Bridge:** Every `typing.Protocol` seam you draw in Part I becomes a physical blast-radius boundary once coding agents touch your codebase. In Chapter 9, `EventRepository`, `PromotionStrategy`, `NotificationObserver`, and `NotificationAdapter` translate straight into verifiable invariants inside `AGENTS.md`, letting you ask an agent to add VIP priority rules or signed webhooks while forbidding edits to `WaitlistService`, domain models, and SQL adapters. In Chapter 11, those same narrow ports let an agentic harness substitute deterministic in-memory fakes and stub servers inside automated verification loops, keeping generated changes fast to test, cheap to review, and structurally unable to leak across layers.
