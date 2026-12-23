# 7. Quality: Reviews, Static Checks, Testing & Security Baseline

Every memorable production incident starts with a green tick. The diff passed formatting checks. A reviewer skimmed it and typed *LGTM*. The happy-path test registered Alice for a two-seat workshop, received HTTP `201`, and called it done. Then, under launch traffic, a capacity of `0` slipped past a loose guard, a retried request double-booked a seat, and an attendee key unlocked an organiser route because authentication had been confused with authorisation. None of those faults needed an exotic distributed-systems bug; each walked straight through a gap where one check stopped and the team assumed another was watching.

Static checks, peer review, dynamic tests, and baseline application security are overlapping nets, not competing ideologies. Reviews and static analysers catch faults *on the page* before execution; dynamic tests provoke failures with boundary and adversarial inputs; security controls assume an attacker rather than a cooperative caller. This chapter condenses all four into a Python 3.12 workflow you can enforce on every change, including changes written by coding agents.

---

## 7.1 Code Reviews and Static Checks

A stubborn myth says you can only verify software by running it. Execution matters (§7.2), yet many serious defects sit plainly in the source: a handle leaked on an early return, a string flowing into arithmetic, a missing state guard, or code quietly breaking an Architecture Decision Record (ADR).

Static checking inspects artefacts without running them, delivering three gains testing cannot match: **earlier detection** (fixing a bad assumption costs minutes, not a migration), **broader path reach** (dormant error branches and hidden sinks), and **knowledge transfer** between engineers reviewing a change.

### 7.1.1 Reviews: Intent, Design, and Security Over Formatting

Modern pull-request review descends from Michael Fagan's **inspection** method at IBM (Fagan, 1976). Its empirical lesson still holds: inspecting small chunks carefully catches more defects before execution than skimming huge diffs. SmartBear's study of Cisco engineering reviews (2006) found the same cliff — defect yield collapses past roughly 400–500 lines per hour or a few hundred lines per sitting. Exhausted reviewers simply stop seeing bugs.

Most teams reserve heavyweight multi-role inspections for high-risk work (auth flows, schema migrations, concurrency) and run lightweight PR reviews daily. As Bacchelli and Bird (2013) documented, automated tools handle mechanical faults so human reviewers can focus on **intent** and **trust**:

- **Intent:** Does this change solve the right problem, match the specification, and respect ADR boundaries? A tidy patch that imports `sqlite3` inside a FastAPI handler still violates Chapter 6's Repository seam.
- **Trust:** Approval transfers ownership to the team. Rubber-stamping to "unblock" a colleague creates false confidence worse than an honest pause.

Four habits keep reviews clear:

1. **Keep diffs small; respond within hours.** A 60-line PR gets read properly the same afternoon; a 1,500-line PR invites fatigue, stale branches, and merge conflicts. When a change waits days for review, authors either context-switch away or stack new branches on unreviewed assumptions so defects cascade. Split unrelated refactors into separate PRs.
2. **Assign invested experts.** Persistence, auth, and outbound networking changes need review from someone who owns that boundary, not whoever clears their inbox first. If you lack context to judge correctness, say so and route the change instead of rubber-stamping it.
3. **Practise repository stewardship.** Ask *"Does this leave the repository healthier?"* rather than *"Would I have written this loop differently?"* Hold the line on correctness, design, missing tests, and security; waive personal taste.
4. **Automate mechanical checks.** Never spend human comments on formatting, import order, or missing annotations.

| Concern | Automated gate | Human reviewer |
|---|---|---|
| Formatting, line length, imports | **Authoritative** (`ruff`) | Skip |
| Type mismatches, unused imports | **Authoritative** (`mypy`) | Check `# type: ignore` lines only |
| Spec alignment (UC/NFR) | Partial (acceptance tests) | **Authoritative** |
| Architecture & ADR compliance | Partial (AST drift checks) | **Authoritative** |
| Security boundaries & SSRF | Partial (pattern/client tests) | **Authoritative** |
| Test oracle strength | Weak without mutation testing | **Authoritative** |

### 7.1.2 Linters, Strict Typing, and Data-Flow Checks

Three automated static-checker families belong in every Python 3.12 project:

- **Linters (`ruff`).** Flag unused imports, shadowed names, suspicious simplifications, mutable defaults, and formatting drift in milliseconds.
- **Strict static typing (`mypy --strict`).** Dynamic Python lets type mismatches survive quietly until runtime, or corrupt values silently:

```python
def seat_fee(unit_price: float, quantity: int) -> float:
    return unit_price * quantity


fee = seat_fee("25.00", 3)  # Runtime returns "25.0025.0025.00" with no crash
# mypy: Argument 1 to "seat_fee" has incompatible type "str"; expected "float"
```

Strict mode matters because partial typing leaves escape hatches: untyped functions default to `Any`, blinding callers across the module.

- **Data-flow analysers.** Trace values across branches to flag unclosed files on early returns, tainted input entering SQL queries, or missing HTTP timeouts. Consider an exporter that calls `open()` without a `with` block:

```python
def export_roster(rows: list[tuple[str, int]], path: str) -> str | None:
    out = open(path, "w", encoding="utf-8")
    for email, seats in rows:
        if seats < 1:
            return None  # Error path: `out` is never closed
        out.write(f"{email},{seats}\n")
    out.close()
    return path
```

On the happy path the file closes; on a single bad row, the early return leaks the file descriptor. Static path analysers flag that pair mechanically even when the acquisition and early return sit a screen apart. Security-focused static scanners (SAST, §7.4) extend this same data-flow technique from resource leaks to untrusted input reaching SQL, shell, or template sinks.

### 7.1.3 Precision, Recall, and Trusting Your Gates

Because static analysers approximate every execution without running code, they trade off two errors:

| | **Tool flags issue** | **Tool stays silent** |
|---|---|---|
| **Real defect** | True positive | **False negative** (missed bug) |
| **Clean code** | **False positive** (noise) | True negative |

**Precision** measures how many alarms are real; **recall** measures how many real bugs are caught. False positives carry compounding social cost: after three noisy PRs, engineers stop reading warnings or add `# noqa` reflexively, missing the real bug on PR four. Google's static-analysis team (Sadowski et al., 2018) explicitly targets low false-positive rates (~10% or lower) because **developer trust is the scarce resource**. Treat a green static report as a *floor*, never proof of correctness.

> **Snapshot (2026-12): Python static-checking configuration.**
>
> Keep volatile rule codes in `pyproject.toml`. `examples/waitlist-app/` pins Python 3.12 with `ruff` and strict `mypy`, relaxing strict function annotations only inside `tests/` and ignoring missing stubs for optional Postgres drivers:
>
> ```toml
> [tool.ruff]
> target-version = "py312"
> line-length = 100
>
> [tool.ruff.lint]
> select = ["E", "F", "I", "UP", "B", "SIM"]
>
> [tool.mypy]
> python_version = "3.12"
> strict = true
> warn_unused_configs = true
> mypy_path = "src"
>
> [[tool.mypy.overrides]]
> module = ["tests.*"]
> disallow_untyped_defs = false
> disallow_incomplete_defs = false
>
> [[tool.mypy.overrides]]
> module = ["psycopg", "psycopg.*"]
> ignore_missing_imports = true
> ```
>
> Run both checks via `uv`:
>
> ```bash
> uv run --directory examples/waitlist-app ruff check .
> uv run --directory examples/waitlist-app mypy src tests
> ```
>
> FastAPI's `Depends(...)` default parameter idiom trips `ruff`'s `B008` rule; `app.py` adds a narrow inline `# noqa: B008` rather than disabling `B008` globally. Keep every suppression specific and justified in review.

---

## 7.2 Testing Fundamentals: Levels, Pyramid, and Input Design

Testing catches defects visible only at runtime. As Dijkstra observed, it shows the *presence* of bugs, never their *absence* — so our job is picking inputs clear enough that surviving defects become rare.

### 7.2.1 Four Core Decisions, FIRST, and Test Doubles

Weak test suites almost always fail one of four decisions:

1. **Selection:** Which finite inputs represent an infinite input space? Combine **black-box** cases (from specs, valid/invalid partitions, boundaries) with **white-box** checks (branches executed). Specs catch *missing* code; branch checks catch dead or unexercised paths.
2. **Adequacy:** When is the suite enough? Coverage is a diagnostic floor, not a target — assertion-free tests can hit 100% coverage while proving nothing.
3. **Oracle:** How do you judge correctness? Prefer **exact values** (`assert reg.email == "amina@example.com"`), **property invariants** (capacity bounds, idempotency), or **differential checks** over slow, non-repeatable human inspection.
4. **Automation:** A test that cannot re-run cheaply in seconds stops protecting against regressions.

Keep unit tests aligned with **FIRST**: **F**ast (milliseconds), **I**ndependent (no shared state or ordering), **R**epeatable (identical across machines, no live clocks or networks), **S**elf-validating (explicit pass/fail assertions), and **T**imely (written with the code).

Choose the lightest **test double** for isolated collaborators:

- **Stub:** returns canned values without inspecting arguments.
- **Mock:** records calls so you can assert interactions (use sparingly; over-mocking couples tests tightly to internal call sequences and breaks during harmless refactors).
- **Fake:** a lightweight working implementation of the real interface.

In `examples/waitlist-app/`, `InMemoryEventRepository` is a genuine fake implementing `EventRepository`, and `InMemoryNotificationSpy` captures emitted `NotificationEvent` records so tests assert on observable domain events rather than mocking private helper methods:

```python
def _build_service() -> tuple[WaitlistService, InMemoryNotificationSpy]:
    spy = InMemoryNotificationSpy()
    svc = WaitlistService(repository=InMemoryEventRepository(), observers=[spy])
    return svc, spy
```

When a service test runs against a working fake and a notification spy, refactoring how `WaitlistService` organises its private helpers leaves every test green while any change in observable behaviour turns red immediately.

### 7.2.2 Testing Levels, the Test Pyramid, and Flakiness

- **Unit tests** isolate one model, guard, or policy — fast and pinpoint-accurate.
- **Integration tests** wire real collaborators together: SQLite queries, or FastAPI requests passing through `TestClient`, Pydantic schemas, exception handlers, and auth middleware. Two units that pass alone still fail together if one lowercases emails and the other matches case-sensitively.
- **Functional, system, and acceptance tests** verify full workflows against stories and NFRs. Chapter 3's `Given / When / Then` scenarios map directly to acceptance tests like `test_full_waitlist_and_fifo_promotion_flow`. A shallow **smoke test** (`GET /health` → `200 {"status": "ok"}`) confirms deployments are alive before deeper probes run.

Cost rises noticeably up the stack, motivating the **test pyramid**:

```text
          /\
         /  \        End-to-End / Smoke (few: slow, broad)
        /----\
       /      \      Integration & Contract (moderate: seams & HTTP)
      /--------\
     /          \    Unit & Boundary (many: fast, precise)
    /------------\
```

Inverting it produces the **ice-cream cone**: slow, brittle E2E suites masking thin unit coverage, where developers re-run red builds hoping they turn green.

Eliminate **flaky tests** at their four root causes: (1) **async timing/races** (never paper over races with `sleep`), (2) **shared mutable state** (build fresh state per test, as `test_api.py` does via `_client()`), (3) **order dependence**, and (4) **live external dependencies** (inject fake transports). Quarantine incorrigible flakes until fixed or deleted.

Finally, **never trust a test you have never seen fail.** Suppose a tired developer accidentally changes `if self.capacity < 1:` to `if self.capacity <= 1:`, rejecting valid single-seat workshops, or changes it to `if self.capacity < 0:`, letting zero-seat events slip through. If your suite passes against both edits, your boundary coverage is decorative. Temporarily flip the guard, confirm the test turns red *for the expected reason*, then revert. **Mutation testing** (`mutmut` in Python) automates this check by injecting dozens of small plausible bugs — flipping `<` to `<=`, changing constants by one, negating guards, and reporting the **mutation score** (killed mutants divided by total mutants). Surviving mutants point straight to weak assertions. Run mutation testing selectively on critical domain modules or changed files rather than every commit, because re-running the suite per mutant takes time.

### 7.2.3 Equivalence Partitioning and Boundary-Value Analysis

**Equivalence partitioning** groups inputs the spec treats identically (including *invalid* classes) and picks one representative per region. Testing capacities `10`, `11`, `12`, and `13` wastes effort checking one behaviour four times while missing negative values. **Boundary-value analysis** probes the exact edges where `<` vs. `<=` and off-by-one bugs cluster: just below, at, and just above each boundary.

| Field | Partition / boundary | Values | Expected outcome |
|---|---|---|---|
| `capacity` | Invalid: negative (`< 0`) | `-1`, `-100` | `ValidationError` |
| `capacity` | Invalid: zero (below min `1`) | `0` | `ValidationError` / HTTP `422` |
| `capacity` | Valid: min boundary (`== 1`) | `1` | Accepted; status `DRAFT` |
| `capacity` | Valid: interior (`> 1`) | `2`, `5` | Accepted |
| `email` | Invalid: empty / missing `@` / edge `@` | `""`, `"not-an-email"`, `"@example.com"`, `"user@"` | `ValidationError` |
| `email` | Valid: mixed case & whitespace | `"Amina@Example.COM "` | Normalised to `"amina@example.com"` |

Notice why both `0` and `-1` earn a slot: `if capacity < 0:` accepts `0` (creating an unbookable event), while `if capacity <= 1:` breaks valid solo sessions. In `pytest`, parametrisation captures the matrix:

```python
@pytest.mark.parametrize("capacity", [0, -1, -100])
def test_event_rejects_non_positive_capacity(capacity: int) -> None:
    with pytest.raises(ValidationError, match="capacity"):
        Event(id="ev-1", title="Launch", capacity=capacity)


def test_event_accepts_minimum_boundary_capacity() -> None:
    event = Event(id="ev-1", title="Solo Session", capacity=1)
    assert event.capacity == 1
    assert event.status == EventStatus.DRAFT
```

The same table-driven style locks down Chapter 5's `EventStatus` and `RegistrationStatus` transitions — every valid edge plus illegal shortcuts (`DRAFT -> FULL`, `OPEN -> DRAFT`, `CANCELLED -> OPEN`, `CONFIRMED -> WAITLISTED`, and `CANCELLED -> CANCELLED`):

```python
@pytest.mark.parametrize(
    ("start", "target"),
    [
        (EventStatus.DRAFT, EventStatus.FULL),
        (EventStatus.OPEN, EventStatus.DRAFT),
        (EventStatus.CANCELLED, EventStatus.OPEN),
        (EventStatus.CANCELLED, EventStatus.CANCELLED),
    ],
)
def test_invalid_event_transitions(start: EventStatus, target: EventStatus) -> None:
    event = Event(id="ev-1", title="Summit", capacity=2, status=start)
    with pytest.raises(InvalidStateTransitionError):
        event.transition_to(target)
```

*Scope note:* Control-flow graphs, cyclomatic complexity, MC/DC, and combinatorial testing are omitted here; see **Appendix C (Further Reading)** when safety-critical or regulated systems require them.

---

## 7.3 Contract Tests and Property Assertions as Executable Specs

A subtle trap breaks even healthy pyramids: **fakes quietly lie.**

`waitlist-app` runs fast tests against `InMemoryEventRepository`, local persistence against `SQLiteEventRepository`, and production Vercel traffic against a managed Postgres adapter — all implementing `EventRepository` (Chapter 6). Over time, adapters drift: case-sensitive SQL lookups vs. lowercase memory lookups, UUID ordering instead of insertion `seq`, or dropped sequence assignments on update. If tests touch only the fake, CI stays green while production breaks.

**Executable contract tests** prevent that drift by running identical assertions written against the `Protocol` across *every* adapter. Here is `examples/waitlist-app/tests/test_repository_contract.py` verbatim:

```python
{{#include ../../examples/waitlist-app/tests/test_repository_contract.py}}
```

Three details make those 85 lines punch far above their weight:

1. **One fixture drives every adapter.** `@pytest.fixture(params=["memory", "sqlite"])` runs every assertion against both implementations. Wiring `"postgres"` into `params` in CI subjects the production adapter to the identical contract automatically.
2. **Semantic edge cases become executable.** Lines 71–80 lock down `count_active_seats`, idempotency hits *and* misses, case-insensitive active email lookup (`"FIRST@EXAMPLE.COM"`), FIFO order (`[r2.id, r3.id]`), and strictly increasing sequence numbers (`r1.seq < r2.seq < r3.seq`). Notice how easily two implementations diverge here: `InMemoryEventRepository` returns deep copies so callers cannot mutate stored state accidentally, preserves `existing.seq` when updating a registration, and sorts waitlisted rows by `(seq, created_at, id)`; `SQLiteEventRepository` enforces `UNIQUE (event_id, idempotency_key)` and `FOREIGN KEY` constraints via SQL schema, queries `ORDER BY seq ASC`, and assigns `seq = cursor.lastrowid` on insert. A contract suite proves both satisfy identical observable semantics despite completely different storage engines.
3. **Storage contracts stay distinct from service invariants.** Lines 82–84 promote `r2` without cancelling `r1`, intentionally asserting `count_active_seats("ev-1") == 2` on a `capacity=1` event to verify both `CONFIRMED` and `PROMOTED` rows count as held seats. Preventing overbooking is `WaitlistService`'s responsibility one layer up.

### Property-Based Invariant Intuition

Example tests check hand-picked paths; **property-based tests** declare universal invariants checked across hundreds of generated operation sequences. For `WaitlistService`, four invariants act as executable specs:

- **Seat bound:** `0 <= active_seats <= capacity` after every valid service operation.
- **Status coherence:** Non-cancelled `OPEN` events satisfy `active_seats < capacity`; `FULL` events satisfy `active_seats == capacity`.
- **Idempotency:** Repeating `register(..., idempotency_key=k)` returns the same `registration.id` with zero extra seats or notifications.
- **FIFO monotonicity:** Under default FIFO promotion, waitlisted rows keep strictly increasing `seq`.

In Python, **Hypothesis** generates adversarial sequences and automatically **shrinks** any failure down to the smallest reproducing counterexample, turning a chaotic 28-step sequence into the exact two calls that broke your invariant (illustrative sketch — `hypothesis` is not installed in `waitlist-app`):

```python
# Illustrative Hypothesis sketch (requires installing `hypothesis`)
from hypothesis import given, strategies as st

@given(
    capacity=st.integers(min_value=1, max_value=10),
    ops=st.lists(st.integers(min_value=0, max_value=20), max_size=30),
)
def test_active_seats_never_exceed_capacity(capacity: int, ops: list[int]) -> None:
    svc = WaitlistService(repository=InMemoryEventRepository())
    event = svc.open_event(svc.create_event("Load Check", capacity=capacity).id)
    active_ids: list[str] = []
    for i, token in enumerate(ops):
        if token % 3 == 0 and active_ids:
            svc.cancel_registration(event.id, active_ids.pop(token % len(active_ids)))
        else:
            reg, _ = svc.register(event.id, f"Guest {i}", f"g{i}@example.com")
            active_ids.append(reg.id)
        assert 0 <= svc.count_active_seats(event.id) <= capacity
```

Even without Hypothesis, asking *"what must stay true regardless of call order?"* sharpens every ordinary test.

---

## 7.4 Application Security Baseline

Functional testing asks *"does it do what users asked?"* AppSec asks *"does it do **only** that when attacked?"* In late 2026, AI-augmented cybersecurity threats — automated reconnaissance, continuous endpoint probing, and rapid exploit generation — have collapsed the window between deploying a careless mistake and facing an automated probe from months to minutes. Security can no longer be bolted on as an afterthought after launch; every line of software must be written with security in mind from commit one.

Keep three terms straight: a **vulnerability** is a weakness you own (an unparameterised query, a missing role check), a **threat** is an actor or event targeting it, and an **exploit** is the concrete technique turning weakness into compromise. That lens protects the **CIA triad** (**Confidentiality**, **Integrity**, and **Availability**) via **defence in depth** (independent layers that fail separately) shifted left into design, static analysis, and automated tests.

### OWASP Top 10:2025 Awareness

Use the **OWASP Top 10:2025** to spot blind spots, never as a tick-box guarantee:

| Risk | Common backend failure | Baseline defence |
|---|---|---|
| **A01 Broken Access Control** | Missing role/owner checks, IDOR, **SSRF** | Deny by default; server authz; strict URL/IP checks |
| **A02 Security Misconfiguration** | Dev fallback keys or debug mode left live | Fail-closed env config; minimal defaults |
| **A03 Supply Chain Failures** | Unpinned or compromised packages | Lockfiles (`uv.lock`), minimal deps, audits |
| **A04 Cryptographic Failures** | Plaintext secrets, `==` token checks | TLS, HMAC-SHA256, `hmac.compare_digest` |
| **A05 Injection** | String-interpolated SQL or shell commands | Parameterised queries, arg arrays |
| **A06 Insecure Design** | Missing trust boundaries / abuse cases | Threat modelling (Ch 3), ADRs (Ch 4) |
| **A07 Authentication Failures** | Accepting missing/forged credentials | Strict `401`, scoped keys, rotation |
| **A08 Integrity Failures** | Unverified webhooks, unsafe deserialisation | Signature checks, pinned builds |
| **A09 Logging & Alerting Failures** | Silent auth errors or logged secrets | Structured events with redaction |
| **A10 Exceptional Conditions** | Fail-open guards, leaked stack traces | Mapped HTTP errors, fail-closed defaults |

### Input Validation and Parameterised SQL

Validate types, lengths, and ranges at the API edge (Pydantic `Field(ge=1, le=100_000)`) *and* inside domain models so internal callers cannot bypass invariants.

For SQL, **never interpolate untrusted input** (`A05:2025 Injection`). Bind every runtime value via placeholders (`?` in `sqlite3`, `%s` in `psycopg`) so the database separates query syntax from data:

```python
# UNSAFE — attacker alters SQL syntax:
# conn.execute(f"SELECT * FROM events WHERE id = '{event_id}'")

# SAFE — event_id is bound strictly as data:
row = self._conn.execute(
    "SELECT id, title, capacity, status, created_at FROM events WHERE id = ?",
    (event_id,),
).fetchone()
```

Note one deliberate nuance in `sqlite_repo.py`: `placeholders = ",".join("?" for _ in statuses)` builds `IN ({placeholders})` inside an f-string solely because `statuses` comes from an internal enum `frozenset` and emits only literal `?` tokens while binding every value via tuple. Never extend that pattern to user strings, column names, or sort keys.

### Authentication vs. Authorisation (Constant-Time Checks)

Keep two HTTP gates clear:

- **Authentication (`401 Unauthorized`):** *Who are you?* Missing or bad `X-API-Key` headers stop here.
- **Authorisation (`403 Forbidden`):** *May you do this?* An authenticated attendee calling `POST /events` or `/cancel` receives `403`.

Enforce authorisation server-side on every route (`Depends(require_organiser)`). Never compare API keys or HMAC digests with `==`, which returns immediately on the first differing byte and lets an attacker infer matching prefixes by measuring response latency across thousands of probes. Use `hmac.compare_digest` so comparison runs in constant time, as in `src/waitlist_app/api/app.py`:

```python
def _resolve_role(api_key: str | None) -> Role:
    if not api_key:
        raise AuthenticationError("Missing X-API-Key header.")
    organiser_key = os.getenv("ORGANISER_API_KEY", "dev-organiser-key")
    attendee_key = os.getenv("ATTENDEE_API_KEY", "dev-attendee-key")
    if hmac.compare_digest(api_key, organiser_key):
        return Role.ORGANISER
    if hmac.compare_digest(api_key, attendee_key):
        return Role.ATTENDEE
    raise AuthenticationError("Invalid API key.")
```

### Secret Hygiene and Supply-Chain Basics

Load secrets from environment variables or a secret manager (`ORGANISER_API_KEY`, `ATTENDEE_API_KEY`, `DATABASE_URL`) — never Git, docs, or `AGENTS.md`. The `"dev-organiser-key"` / `"dev-attendee-key"` fallbacks above exist purely for zero-setup local tests; **deployed services must set real secrets and fail closed if missing**. Never log raw `Authorization` headers, API keys, webhook secrets, or connection URLs, and override `__repr__` on secret-bearing adapters. On the supply-chain side (`A03:2025`), treat every new package as a trust decision: keep runtime dependencies minimal (`waitlist-app` needs only `fastapi`, `pydantic`, and `uvicorn` in core) and pin exact transitive versions with `uv.lock` so upstream releases cannot quietly alter production builds.

### Outbound SSRF Awareness

Any server feature posting to a configured or user-supplied URL (such as webhooks) creates **Server-Side Request Forgery (SSRF)** exposure (`A01:2025`). Pointing a URL at `http://127.0.0.1` or `http://169.254.169.254/latest/meta-data/` tricks your server into probing internal endpoints. Baseline controls enforce HTTPS only, reject `user:pass@` URLs, resolve DNS and block loopback, link-local, multicast, and RFC 1918 ranges, re-validate before connecting, and **explicitly disable automatic HTTP 3xx redirects** so a public URL cannot `302` inward. Offline fake-transport tests hide unsafe client defaults (like `urllib.request.urlopen()` following redirects) — test the redirect handler directly. Chapter 9 walks through these webhook controls in `waitlist-app`, and Chapter 11 (§11.4) extends them to agentic security: prompt injection, sandboxing, secret isolation, and egress control.

---

## 7.5 Running-Example Milestone: `ch07` Verification Suite

Run all three verification gates from the repository root:

```bash
uv run --directory examples/waitlist-app ruff check .
uv run --directory examples/waitlist-app mypy src tests
uv run --directory examples/waitlist-app pytest -q
```

Here is the exact breakdown of the **v1 baseline suite** (`42` core tests added at tag `ch07`, plus `1` characterisation test added at tag `ch08` = **`43 passed`**):

| Test file | Tests | Focus |
|---|---:|---|
| `tests/test_state_machine.py` | 27 | Capacity boundaries (`0`, `-1`, `-100`, `1`), blank title, invalid emails, event & registration state transitions |
| `tests/test_repository_contract.py` | 4 | Parametrised contract (`[memory]`, `[sqlite]`): CRUD, seat counts, idempotency, case-insensitive email, FIFO `seq` |
| `tests/test_waitlist_service.py` | 6 | UC-1–UC-4 acceptance: waitlist/FIFO promotion, reopen on empty waitlist, idempotent replay, duplicate email, invalid states, not-found |
| `tests/test_api.py` | 5 | FastAPI & AppSec baseline: public `/health`, `401`, `403`, `422` (`capacity=0`), `201` → `200` idempotent replay & cancellation |
| **Subtotal (`ch07`)** | **42** | **Core quality, contract, acceptance & AppSec baseline** |
| `tests/test_characterisation.py` *(`ch08`)* | 1 | Locks v1 JSON response shapes before Part II/III changes |
| **Total v1 baseline** | **43** | **All green (`43 passed`)** |

*Forward pointer:* In **Chapter 9**, adding VIP waitlist priority and signed webhooks contributes 47 tests in `tests/test_vip_and_webhooks.py`, expanding the suite from **`43 passed` to `90 passed`**.

Notice how `tests/test_api.py` isolates each test with a fresh `InMemoryEventRepository` injected via `create_app(service=...)` — zero open sockets, zero shared state, sub-second execution:

```python
def test_missing_and_invalid_api_key_return_401() -> None:
    client = _client()
    assert client.post("/events", json={"title": "E", "capacity": 1}).status_code == 401
    assert (
        client.post(
            "/events",
            json={"title": "E", "capacity": 1},
            headers={"X-API-Key": "wrong-key"},
        ).status_code
        == 401
    )


def test_attendee_cannot_perform_organiser_actions() -> None:
    client = _client()
    resp = client.post(
        "/events",
        json={"title": "Restricted Event", "capacity": 5},
        headers=ATTENDEE_HEADERS,
    )
    assert resp.status_code == 403
```

At the service layer, `tests/test_waitlist_service.py` asserts side-effect discipline alongside return values — proving that an idempotent replay neither increments seat usage nor fires duplicate notifications:

```python
def test_idempotency_replay_returns_original_without_extra_notifications() -> None:
    svc, spy = _build_service()
    event = svc.open_event(svc.create_event("Workshop", capacity=1).id)

    first, is_replay_1 = svc.register(
        event.id, "Alice", "alice@example.com", idempotency_key="req-abc"
    )
    count_after_first = len(spy.events)

    second, is_replay_2 = svc.register(
        event.id, "Alice", "alice@example.com", idempotency_key="req-abc"
    )

    assert is_replay_1 is False
    assert is_replay_2 is True
    assert first.id == second.id
    assert len(spy.events) == count_after_first
    assert svc.count_active_seats(event.id) == 1
```

Checking `len(spy.events) == count_after_first` turns NFR-2 (idempotency without duplicate side effects) into an unambiguous oracle rather than hoping a retry only looks clean in the HTTP response body.

---

## 7.6 Try This

Run these four 15-minute checks on an active repository you maintain:

> **Try this 1 — Promote three review comments into static gates.**
> Scan your last ten PRs for comments about formatting, import order, missing types, or unused variables. Enable the matching `ruff` and `mypy --strict` rules (new modules first on legacy codebases), keep suppressions narrow with named rule codes, and verify CI fails loudly on a deliberate type mismatch before removing it.

> **Try this 2 — Build one boundary-value matrix.**
> Pick a numeric bound, date range, or identifier validator. Write its valid/invalid partitions and edge values (below, at, above) as one `@pytest.mark.parametrize` test. Flip `<` to `<=` temporarily and confirm the test fails for the right reason before reverting.

> **Try this 3 — Turn one fake into a contract test.**
> Extract a `pytest` fixture with `params=["memory", "real"]` around one repository or adapter port. Run three core assertions (round-trip persistence, missing-item lookup, and ordering/uniqueness) against both implementations to flush out silent drift.

> **Try this 4 — Run a 15-minute AppSec sweep.**
> Check your repo for: (1) SQL built with f-strings or `+`, (2) secrets compared with `==` instead of `hmac.compare_digest`, (3) write routes missing server-side `401`/`403` checks, and (4) outbound HTTP calls lacking timeouts, private-IP blocking, or disabled redirects. Ship the top fix with a regression test directly exercising the real guard.

---

> **Agent Bridge:** Every deterministic gate built in this chapter — `ruff`, `mypy --strict`, boundary suites, parametrised `EventRepository` contract tests, and AppSec checks on `401`/`403`, parameterised SQL, constant-time comparison, and outbound redirects — becomes load-bearing harness infrastructure in Part III. Coding agents generate plausible code quickly, yet without clear executable gates they quietly weaken assertions, let adapters drift, or miss unsafe client defaults such as automatic HTTP redirects. In **Chapter 9**, these suites anchor the verification contract for agent-built features; in **Chapter 11 (§11.3)**, they harden into **agent-proof test suites** protected by CI guarded-file checks, suppression budgets, and independent evaluator runs so no agent can pass a build by moving the goalposts.
