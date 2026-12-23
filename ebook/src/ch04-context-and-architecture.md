# 4. System Context and Architecture Views

You can build a working backend without a single diagram. Teams do it every week: a FastAPI route here, a direct `sqlite3` write there, a background task bolted onto a handler to meet Friday's demo. For the first month it ships fast. Then you deploy to a serverless platform with an ephemeral filesystem and watch registrations vanish between cold starts. Or a client retries a timed-out `POST` and claims two seats. Like renovating a house without knowing which walls are load-bearing, software reveals its invisible structure during a production incident rather than a design review.

Chapter 3 covered *what* the system must do: stories, MoSCoW priorities, use cases, and non-functional requirements (NFRs). This chapter turns from problem to solution. Before modelling individual classes (Chapter 5) or picking implementation patterns (Chapter 6), you decide where the system stops, which actors and external services cross its boundary, how its runtime and code structures separate concerns, and *why* the expensive choices were made. Captured as plain-text Mermaid diagrams and lightweight Architecture Decision Records (ADRs), those choices become durable artefacts your team (and later your coding agents) can enforce.

---

## 4.1 The Role of Architecture

### 4.1.1 Externally Visible Properties and the Cost-of-Change Test

A system's architecture is the set of **structures** needed to reason about it: its parts, their externally visible properties, and the relationships among them (Bass, Clements, and Kazman, 2021).

Two phrases do the heavy lifting:

- **Externally visible properties.** Architecture deals with the *outside* of each part (what it offers, requires, and guarantees) not its private internals. "The service reaches storage solely through `EventRepository`" is an architectural statement. "The in-memory adapter stores records in a Python `dict`" is an implementation detail.
- **Multiple structures.** A system has different structures depending on the lens: Python packages in `src/`, running processes exchanging HTTPS and SQL, and deployment mappings onto serverless hosts. Mixing them into one picture breeds confusion (§4.3 separates them).

One pragmatic test distinguishes architecture from routine coding: **how expensive is it to reverse?** Changing a helper's parameters takes five minutes. Choosing between an ephemeral local SQLite file and a managed Postgres adapter shapes deployment, testing, concurrency, and recovery for years. Architecture is deciding those high-cost choices on purpose before code hardens around accidental defaults.

### 4.1.2 Design as a Continuum — and the Right Fidelity

Architecture and design are not separate silos; they form one continuum across scales:

| Scale | Core question | Waitlist-service example | Artefact |
|---|---|---|---|
| **Architecture** | System boundaries and hard-to-reverse choices? | Ephemeral serverless API + managed Postgres behind a port | Context/C4 L1–2, ADRs (Ch 4) |
| **High-level design** | How do subsystems divide responsibilities? | `api/`, `services/`, `domain/`, `ports/`, `adapters/` rules | Layered dev view (Ch 4, 6) |
| **Detailed design** | Which classes, states, and sequences realise each flow? | State enums; last-seat promotion sequence | Mermaid UML (Ch 5) |
| **Implementation** | Which data structures and queries execute the rule? | `(seq, created_at, id)` tie-breaker; constant-time auth check | Python code & tests (Ch 6–7) |

Each level constrains the one below it and is realised by it. Clever SQL cannot rescue state written to an ephemeral container filesystem; a neat diagram cannot survive code that bypasses its interfaces under deadline pressure. Developers make micro-architectural choices constantly, so teams keep intended and actual architecture aligned by storing concise diagrams beside the code and checking pull requests against them.

Watch your **fidelity**. Jumping straight to column types and retry backoff tables before agreeing on system boundaries locks in premature commitments. Staying too vague ("build a scalable waitlist") leaves nothing concrete to critique. Aim for sketches that are **rough** (easy to revise), **structurally solved** (major boxes, directions, and failure paths connected), and **bounded** (explicitly excluding out-of-scope work).

### 4.1.3 What Makes an Architecture Good?

There is no single "best" architecture, only trade-offs fitted to your constraints. Four properties separate deliberate architectures from accidental ones:

1. **Satisfies critical NFRs.** Functional goals fit many shapes; quality goals — cold-start budgets, idempotency, strict authorisation, zero lost seats — rule most of them out.
2. **Makes likely changes cheap.** You cannot optimise every axis at once, so isolate the decisions most likely to churn: storage engines, notification channels, promotion policies, and external APIs.
3. **Fits inside a human head.** Conceptual integrity (a few consistent ideas applied everywhere) beats local cleverness (Brooks, 1975/1995). People violate boundaries they cannot remember.
4. **Builds and tests in isolation.** A design that forces every unit test to spin up a cloud database ruins feedback loops (Chapter 7).

> **Trade-off principle:** You cannot maximise every quality simultaneously. Strong designs bargain consciously — trading a few interface lines today for fast local tests and swappable storage tomorrow, and write that bargain down.

### 4.1.4 Quality-Attribute Scenarios

"The service must be fast and resilient" rules out zero designs. Turn vague adjectives into **quality-attribute scenarios** (Bass, Clements, and Kazman, 2021). The textbook form has six parts (source, stimulus, artefact, environment, response, response measure); four carry the weight in practice:

- **Environment:** operating condition (normal load, timeout, degraded dependency, migration).
- **Stimulus:** arriving event (retried `POST`, unreachable webhook, backend switch).
- **Response:** observable system action.
- **Response measure:** concrete threshold separating pass from fail.

Three scenarios for the Event Sign-up & Waitlist Service:

- *Idempotent retry (NFR-2):* **During** a client timeout *(environment)*, an attendee retries `POST /events/{id}/registrations` with the same `Idempotency-Key` *(stimulus)*; the service **returns the original registration** *(response)* **with zero extra seats consumed and zero duplicate notifications** *(measure)*.
- *Degraded webhook:* **While** a webhook target returns HTTP `500` or times out *(environment)*, an attendee books a seat *(stimulus)*; the service **commits the registration and logs a warning** *(response)* **within warm p95 < 200 ms, excluding outbound webhook latency** *(measure)*.
- *Storage portability:* **When** promoting from local dev to serverless prod *(environment)*, an engineer switches `STORAGE_BACKEND` from `sqlite` to `postgres` *(stimulus)*; the app **runs unchanged** *(response)* **with zero edits outside `factory.py` and `adapters/`, passing the shared contract suite** *(measure)*.

Each scenario dictates structure directly: no `sqlite3` in routes, no booking failure on outbound HTTP errors, and idempotency checks *before* capacity rules. A quality without a scenario is an opinion.

When reviewing an architecture proposal, run those three or four scenarios **on paper** before writing production code. Trace where each stimulus enters, which boundary absorbs it, and what fails if that boundary is breached. If two engineers walk the same scenario and trace completely different boxes, the diagram is still too vague to build from.

---

## 4.2 Context Diagrams, Block Diagrams, and C4 Levels 1–2 in Mermaid

Three lightweight visuals cover almost every architectural conversation before UML enters in Chapter 5.

### 4.2.1 System Context Diagrams

Start at the widest zoom: draw a hard box around your entire system and map what sits *outside* it. A **system context diagram** contains only three elements:

1. **Your system** as one black box — no internal modules or frameworks.
2. **Actors** split by real permission boundary (`Organiser` vs. `Attendee`, never a vague "User").
3. **External systems and stores** crossing the boundary — databases, identity providers, email/webhook channels.

Label every arrow with a verb and, across trust boundaries, the governing auth header or protocol. Leave out-of-scope features (such as v1 payments or SSO) off the canvas to curb scope creep early.

If you have ever studied Systems Analysis and Design, you will recognise this view immediately: a system context diagram is the direct modern descendant of the classic **Level-0 Data Flow Diagram (DFD)** — the same boundary discipline, now written in plain text beside the code. When teaching DFDs, I used to call a process with outputs and no inputs the **Big Bang Theory**: *there was nothing, it blew up, and out came the universe.* Great for cosmology, useless for software. Every datum leaving a box must have a real origin or source, and every datum entering must go somewhere intentional.

![System Context Diagram](assets/diagrams/context.svg)

In ten seconds, that diagram settles four boundaries: two distinct `X-API-Key` roles, optional `Idempotency-Key` retries, managed storage abstracting local SQLite vs. production Postgres, and outbound notifications leaving through a pluggable external channel.

### 4.2.2 Block Diagrams

During the first fifteen minutes of discovery, a **block diagram** — informal labelled boxes and arrows showing coarse subsystems or data flows — lets a team argue structure without debating notation rules. It excels at early alignment ("does the worker push to the API, or pull from the queue?").

A quick text sketch often beats opening a diagramming tool while ideas are still shifting:

```text
[Clients] --HTTPS--> [FastAPI Routes] --> [Waitlist Service] --> [Storage Port]
                                                 |
                                                 +--> [Notification Port] --> [External Channel]
```

That single sketch settles the direction of control in ten seconds — clients never touch storage directly, and notifications hang off the service layer rather than the database. Yet know precisely where block diagrams mislead:

- **Blurred process boundaries.** Adjacent boxes might be Python packages in one process or separate network services across a VPC. Mark deployment boundaries before planning infrastructure or latency budgets.
- **Hidden failure modes.** A plain arrow to "Notification Port" does not tell a reader whether a broken webhook rolls back the booking, retries asynchronously, or fails open with a warning. Label sync versus async edges and failure assumptions explicitly.
- **Fast decay.** Give block sketches a title and date; promote durable ones into C4 Levels 1–2 inside Git so they do not become screenshots buried inside closed chat threads.

### 4.2.3 C4 Levels 1–2 in Mermaid

Simon Brown's **C4 model** zooms like a map: **Context** (L1), **Containers** (L2), **Components** (L3), and **Code** (L4). *Container* here does **not** mean Docker: it means any separately runnable or deployable application, API, worker, or data store.

Levels 1 and 2 deliver most of the daily value:

- **Level 1 (Context):** actors and external dependencies (Figure 1 above).
- **Level 2 (Container):** zooms inside the system box to reveal major deployable units, adapter boundaries, technologies, and protocols (`HTTPS + JSON`, `Parameterised SQL`, `HTTPS + HMAC-SHA256`).

![Container Diagram](assets/diagrams/c4-containers.svg)

*(Note: This figure renders directly from the live single-source Mermaid file `diagrams/c4-containers.mmd`, so it already displays the `VIP` strategy and `Signed Webhook` slots added later in Chapter 9. At the `ch04` baseline, only `FIFO` and console/spy notifications are active.)*

We deliberately stop C4 at Level 2. Levels 3 and 4 zoom inside one codebase, where UML class, sequence, and state diagrams (**Chapter 5**) give sharper standard semantics for lifecycles and race conditions without brittle boilerplate. Before drawing any Level 2 box, apply a quick sanity check: can you name its **single responsibility**, its **runtime technology**, and **every arrow crossing its boundary**? If you have to write "misc helpers and shared logic" inside a box, split it or demote it out of the container view.

Three mistakes routinely ruin otherwise solid C4 diagrams:

- **Unlabelled arrows.** An arrow saying nothing forces readers to guess whether the call is synchronous HTTPS, a parameterised SQL query, or an async event — the exact details that govern latency, failure isolation, and security reviews.
- **One "Database" box shared invisibly across boundaries.** If an analytics script or second service reads straight from the same tables, draw that arrow. Hidden shared storage turns independent deployments into silent coupling.
- **Over-crowding the canvas.** Once a Level 2 view crosses roughly a dozen boxes, readers stop trusting it. Group internal modules under a single container and zoom in only where a decision actually hurts.

### 4.2.4 Plain-Text Mermaid vs. Whiteboard PNGs

Exporting `architecture-final-v3.png` from Miro or Lucidchart into a wiki traps structure outside version control. Pull requests cannot diff it, grep cannot search it, and nobody knows whether it matches production.

Plain-text Mermaid (`.mmd`) files committed alongside the code fix all of that. Here is `diagrams/context.mmd`:

```text
flowchart LR
    organiser["Organiser<br/>(Person)"]
    attendee["Attendee<br/>(Person)"]

    system["Event Sign-up &amp; Waitlist Service<br/>(FastAPI on Vercel)"]

    storage[("Managed Database<br/>(SQLite local / Postgres prod)")]
    notifier["Notification Provider<br/>(Console / Email / Webhook)"]

    organiser -->|"Creates, opens, cancels events<br/>(X-API-Key: organiser)"| system
    attendee -->|"Registers, joins waitlist, cancels<br/>(X-API-Key: attendee, Idempotency-Key)"| system
    system -->|"Reads &amp; writes events<br/>and registrations"| storage
    system -->|"Emits confirmation, promotion<br/>and cancellation events"| notifier
```

| Property | Whiteboard PNG | Mermaid `.mmd` in Git |
|---|---|---|
| **PR diffs** | Opaque binary blob | Line-by-line diff beside the code |
| **Searchability** | Invisible to `rg` / `git grep` | Searchable for ports, headers, actors |
| **Drift checks** | Manual; usually stale quickly | Automated via CI (`verify_book.py`, `check_drift.py`) |
| **Single source** | Diverges across slides and wikis | One file rendered to SVG/PDF and mirrored |
| **Ownership** | Tied to a SaaS board licence | Governed by repo branch protection |
| **Tool readability** | Fragile vision parsing of labels | Native text stream for scripts and agents |

Canonical `.mmd` files live in `diagrams/` and mirror byte-for-byte into `examples/waitlist-app/docs/diagrams/`. Using standard `flowchart LR` syntax rather than Mermaid's experimental `C4Context` macro keeps renders crisp and durable across CLI upgrades and ebook builds (HTML, EPUB, and LaTeX PDF).

---

## 4.3 Architectural Views: Separating Concerns with 4+1

No single diagram answers every stakeholder's question. ISO/IEC/IEEE 42010:2022 captures this rule formally: describe architecture through **multiple views**, each addressing a distinct concern.

### 4.3.1 Kruchten's 4+1 View Model

Philippe Kruchten's **4+1 View Model** (1995) keeps four core perspectives clear, tied together by scenarios:

| View | Audience | Question | Artefact in this book |
|---|---|---|---|
| **Logical** | Developers, domain experts | What are the concepts and rules? | UML class & state diagrams (Ch 5) |
| **Process** | Backend, integrators | What runs concurrently and coordinates? | C4 L2 (Ch 4), sequence diagrams (Ch 5) |
| **Development** | Programmers, reviewers | Where does code live; what may import what? | Layered package hierarchy (Ch 4, 6) |
| **Physical** | Platform/SRE, ops | What deploys onto which nodes and networks? | Serverless + managed DB topology (Ch 4, 8) |
| **+1 Scenarios** | Everyone | Do all four views agree end to end? | Ch 3 use cases & NFR scenarios |

Walk **UC-2 (Register / Join Waitlist)** across all four views: *Logical* checks state transitions (`OPEN → FULL`); *Process* checks concurrent retries and webhook timeouts; *Development* keeps routes free of SQL; *Physical* confirms writes land in durable Postgres rather than ephemeral disk. Run the same walk for **UC-3 (Cancel Registration and Auto-Promote)**: *Logical* verifies that cancelling a confirmed seat promotes the next waitlisted attendee rather than dropping the seat back to `OPEN`; *Process* checks whether cancelling and promoting happen in order and when the `REGISTRATION_PROMOTED` notification fires; *Development* ensures promotion policy stays inside `PromotionStrategy` rather than branching inside route handlers; *Physical* confirms insertion order (`seq`) remains consistent across serverless instances. Whenever a scenario breaks between two views, you caught a real defect before coding.

### 4.3.2 Structures Versus Views — and Aligning C4

A **structure** exists in the real system; a **view** is one picture of it (Bass, Clements, and Kazman, 2021). Three structure families matter:

- **Module structures** (static code): packages, classes, *depends-on* edges (Logical, Development).
- **Component-and-connector structures** (runtime): processes, APIs, databases, *calls* edges (Process, C4 L2).
- **Allocation structures** (environment): software mapped to cloud hosts, repos, or teams (Physical).

Confusing them causes silent misreads — one engineer reads a `Notifications` box as a Python package while another plans a standalone microservice. Label the structure, title the view, and name the audience.

You do not need separate C4 and 4+1 binders. Map them cleanly onto one lean `docs/` folder: `context.mmd` frames all views; `c4-containers.mmd` anchors Process and coarse Physical; the layered module rules (§4.4) document Development; Ch 5 Mermaid UML handles Logical and detailed Process ordering; Ch 3 specs provide +1 Scenarios.

---

## 4.4 Describing Architecture and Lightweight ADRs

Architecture stuck in one engineer's head is a bus-factor risk. An eighty-page document locked in a wiki rots by week three. Aim between them: a **short living overview** beside the code, backed by **lightweight, immutable ADRs**.

### 4.4.1 Five-Part Living Overview

Keep `docs/architecture.md` readable in ten minutes:

1. **Context and goals:** actors, out-of-scope edge, and driving quality-attribute scenarios.
2. **Constraints and decisions:** hard runtime/regulatory limits plus links to accepted ADRs.
3. **Selected views:** only views that earn their upkeep (C4 L1–2, module layers, Ch 5 UML).
4. **Key scenarios:** two or three critical flows walked across views.
5. **Risks and open questions:** unresolved trade-offs admitted honestly rather than hidden.

### 4.4.2 Development View and Dependency Inversion

The single most useful rule in the **development view** is **allowed import direction**. Place stable policy in the centre and volatile infrastructure at the edges:

| Layer (`src/waitlist_app/`) | Responsibility | May import | Must NOT import |
|---|---|---|---|
| **`api/`** *(Presentation)* | HTTP routing, validation, API-key checks | `services/`, `domain/`, `factory.py` | `sqlite3`, `psycopg`, raw SQL, HTTP clients |
| **`services/`** *(Application)* | Use-case orchestration (`WaitlistService`) | `domain/`, `ports/` | `adapters/`, FastAPI, DB drivers |
| **`domain/`** *(Core policy)* | Models, state enums, `PromotionStrategy` | Python stdlib only | `api/`, `services/`, `ports/`, `adapters/` |
| **`ports/`** *(Interfaces)* | `Protocol` contracts | `domain/` | Concrete `adapters/`, DB/HTTP libs |
| **`adapters/`** *(Infrastructure)* | Memory, SQLite, Postgres, webhook impls | `ports/`, `domain/`, driver libs | `api/`, `services/` |

Notice **dependency inversion**: `ports/` owns the contract (`EventRepository`, `NotificationObserver`), and `adapters/` conform to it from below using Python 3.12 `typing.Protocol`. Swapping databases or transport libraries never drags `domain/` or `services/` along, and static checks (Chapter 7) can flag forbidden imports automatically.

### 4.4.3 Lightweight Architecture Decision Records (ADRs)

Diagrams show *what* exists; they rarely show *why*. Six months later, a newcomer wonders why a tiny app hides SQL behind a `Protocol`, deletes the seam, and resurrects an ephemeral-disk bug.

A **lightweight ADR** (Michael Nygard, 2011) prevents that amnesia in 20–30 lines under `docs/adr/NNNN-short-kebab-title.md`:

- **Header:** number, title, **Status** (`Proposed`, `Accepted`, `Deprecated`, `Superseded by ADR-NNNN`), **Date**, optional milestone.
- **Context:** neutral statement of forces and constraints.
- **Decision:** active, crisp statement of what you chose.
- **Consequences:** *both* upsides and real trade-offs accepted.

*(Appendix B includes a ready-to-copy ADR template.)*

**Keep ADRs immutable:** once `Accepted`, never silently rewrite an ADR when reality shifts. Write a new numbered ADR and mark the old one `Superseded by ADR-NNNN`, preserving *why* the design evolved:

```text
# ADR 0001 — Repository and Adapter for Vercel Serverless Persistence
- Status: Accepted
  (Later, if the platform changes: Superseded by ADR-0007)
```

Teams also benefit from keeping ADR writing lightweight in review. Discuss trade-offs directly in the pull request while the ADR is `Proposed`, merge it alongside the code implementing the choice, and resist polishing the prose into a formal memo. A blunt, truthful paragraph written on the day you made the call beats an eloquent essay nobody ever finishes.

### 4.4.4 Avoiding ADR Theatre

Write ADRs only for choices that are costly to reverse, surprising to a cold reader, or cross-cutting, not routine hygiene:

| Write an ADR | Leave in PR / linter / issue |
|---|---|
| Persistence boundary or serverless constraint | `ruff` line length or formatting rules |
| Auth scheme, secret hygiene, SSRF (Server-Side Request Forgery, unpacked in Chapter 7) boundaries | Local helper naming or refactoring |
| Sync vs. async side effects & idempotency rules | Ordinary CRUD fields inside existing schemas |
| New runtime dependency or optional extra | Patch dependency bumps without API shifts |
| Swappable policy seams (`Strategy`, `Adapter`) | Routine bug fixes restoring documented behaviour |

---

## 4.5 Running-Example Milestone (`ch04`): First Two ADRs and Ports

At Git tag **`ch04`** in `examples/waitlist-app/`, two accepted ADRs lock down v1's core boundaries before Chapter 5 dives into UML lifecycles and concurrency sequences.

### 4.5.1 ADR 0001 — Persistence Port for Serverless Deployment

Vercel Python serverless functions have ephemeral filesystems and concurrent instances: writing SQLite locally loses registrations across cold starts and splits state. Yet demanding a remote Postgres server for every local test destroys feedback speed.

ADR 0001 (`docs/adr/0001-repository-and-adapter-for-vercel-persistence.md`) isolates all persistence behind `EventRepository` in `src/waitlist_app/ports/repositories.py`:

```python
{{#include ../../examples/waitlist-app/src/waitlist_app/ports/repositories.py:event_repository_port}}
```

Three adapters satisfy it: `InMemoryEventRepository` (fast tests), `SQLiteEventRepository` (local persistence and SQL contract checks), and `PostgresEventRepository` (production via `DATABASE_URL` when `STORAGE_BACKEND=postgres`). `create_waitlist_service()` in `src/waitlist_app/factory.py` picks the adapter from environment variables. The honest trade-off is modest upfront interface code — repaid immediately by shared contract tests and zero vendor SDK leakage into `services/` or `domain/`.

> **Snapshot (2026-12): Serverless Python persistence on Vercel.** Vercel Python functions run on ephemeral filesystems, so production binds a managed Postgres database (such as Neon) via `DATABASE_URL` with `STORAGE_BACKEND=postgres`. `psycopg` stays an optional `postgres` extra in `pyproject.toml` so local dev and CI installs remain lightweight. Verify your platform's current docs if native persistent volumes are later introduced.

### 4.5.2 ADR 0002 — Promotion Strategy and Idempotency

Waitlist v1 promotes earliest-first (FIFO), while Chapter 3 reserves VIP priority for a follow-up milestone. Meanwhile, HTTP retries on `POST /events/{event_id}/registrations` risk double-booking or confusing `409 Conflict` responses.

ADR 0002 (`docs/adr/0002-waitlist-promotion-strategy-and-idempotency.md`) introduces two commitments:

1. **Strategy seam:** `PromotionStrategy` in `src/waitlist_app/domain/strategies.py` selects the next waitlisted attendee, shipping `FifoPromotionStrategy` as default. Adding VIP priority later adds one class and factory branch without rewriting cancellations.
2. **Idempotency key:** an optional `Idempotency-Key` header is persisted as `(event_id, idempotency_key)` and checked *before* duplicate-email or capacity rules, returning the original registration without duplicate notifications (NFR-2).

```python
{{#include ../../examples/waitlist-app/src/waitlist_app/domain/strategies.py:promotion_strategy}}
```

The explicit **trade-off** is storage coupling: `EventRepository` must expose `get_registration_by_idempotency_key()` and guarantee deterministic insertion-sequence ordering (`seq`), rather than relying on unordered rows or coarse timestamps.

At `ch04`, our core architectural artefacts sit side by side in version control:

| Artefact path | Role | Reused next in |
|---|---|---|
| `docs/diagrams/context.mmd` | C4 L1 system boundary & auth roles | `AGENTS.md` scope (Ch 9) |
| `docs/diagrams/c4-containers.mmd` | C4 L2 runtime containers & ports | Module placement & reviews (Ch 6, 9) |
| `docs/adr/0001-*.md` | Serverless persistence port decision | Architectural invariants (Ch 9, 11) |
| `docs/adr/0002-*.md` | Promotion strategy & idempotency seam | VIP extension & contract tests (Ch 6, 9) |
| `src/waitlist_app/ports/repositories.py` | Storage `Protocol` contract | Shared adapter tests (Ch 7) |
| `src/waitlist_app/domain/strategies.py` | Waitlist policy `Protocol` & FIFO default | Strategy pattern & Step 2 VIP (Ch 6, 9) |

Notice how every artefact traces backwards to a Chapter 3 requirement or deployment constraint and forwards to implementation, testing, and agent context. **Chapter 5** steps inside those walls with Mermaid UML class, sequence, and state diagrams.

---

## 4.6 Try This

Spend 15–20 minutes on an active repository:

> **Try this 1 — Commit a C4 Level 1 context diagram.**
> Create `docs/diagrams/context.mmd` using `flowchart LR`. Draw your service as one box, split human roles by permission, list every external store/channel, and label trust boundaries with auth headers or protocols. Open a PR and compare the diff against a wiki PNG.

> **Try this 2 — Draw C4 Level 2 and check blast radius.**
> Add `docs/diagrams/c4-containers.mmd` covering runnable units and major boundaries. Circle every box touched by a recent painful change; if it crossed half the diagram, name the missing boundary.

> **Try this 3 — Write one 25-line ADR.**
> Capture a quirk newcomers always question ("why no local files?", "why synchronous webhook?"). Commit `docs/adr/0001-<slug>.md` with Context, Decision, and Consequences, including at least one genuine downside.

> **Try this 4 — Sharpen one vague quality requirement.**
> Rewrite "must be fast", "resilient", or "easy to swap" as a four-part scenario (Environment, Stimulus, Response, Response Measure). Check whether your C4 L2 diagram actually supports passing it.

---

> **Agent Bridge:** None of these artefacts belong in a forgotten wiki. In **Chapter 9**, the actors, external systems, and out-of-scope edge in `context.mmd` become the **Scope and System Boundaries** section of `AGENTS.md`, preventing coding agents from inventing stray integrations or writing production state to ephemeral disk. Your C4 Level 2 diagram shows an agent *where* new code belongs before it opens a file, and ADRs 0001–0002 crystallise into verifiable **architectural invariants** ("data access only via `EventRepository`", "promotion policy only via `PromotionStrategy`") enforced by reviews and CI drift checks.

---

### Sources

- Bass, L., Clements, P., and Kazman, R. (2021). *Software Architecture in Practice* (4th ed.). Addison-Wesley.
- Brooks, F. P., Jr. (1975; anniversary ed. 1995). *The Mythical Man-Month*. Addison-Wesley.
- Brown, S. *The C4 Model for Visualising Software Architecture*. [c4model.com](https://c4model.com/).
- ISO/IEC/IEEE (2022). *ISO/IEC/IEEE 42010:2022 — Architecture description*. [iso.org](https://www.iso.org/standard/74393.html).
- Kruchten, P. (1995). "Architectural Blueprints — The 4+1 View Model of Software Architecture." *IEEE Software* 12(6), 42–50.
- Nygard, M. (2011). "Documenting Architecture Decisions." [cognitect.com](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions).
