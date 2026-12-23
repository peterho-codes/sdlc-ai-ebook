# 9. Your Diagrams Are the Agent's Context

Most teams adopt coding agents the same way they once adopted Stack Overflow: they paste a two-sentence request into a prompt box, accept whatever compiles, and discover the architectural damage six weeks later. When the result drifts from team conventions, leaks an internal boundary, or quietly drops a security requirement, the usual reaction is to blame the model. Yet if you handed a brand-new senior contractor the same two-sentence Slack message — no system diagram, no state machine, no decision record, no test contract — you would get the exact same guess-driven code.

Part II is the hinge of this book. Students and colleagues often ask me: *what comes first — documentation and diagrams before code?* Influenced heavily by my day job in machine learning and data quality assurance, I always open high-level discussions with **block diagrams** to build a shared, modular understanding of the process before anyone writes a function. In ML work, you never train a model blind before mapping where data enters, how it is validated, and where it exits; software is no different. While detailed PRDs help today's coding agents nail specific requirements, **diagrams as context** enforce **continuity and flow** from design straight into code.

Nothing you drew or documented in Part I was wasted ceremony for a pre-AI world. Your context diagram, Architecture Decision Records (ADRs), Mermaid UML diagrams, design patterns, use cases, non-functional requirements (NFRs), and contract tests are already the clearest context package a coding agent can read. In the agentic SDLC, those artefacts stop sitting passively in wikis and start acting as executable infrastructure: they define scope, constrain blast radius, supply verification oracles, and give both humans and agents a shared source of truth.

---

## 9.1 The Empty-Prompt Trap

Consider two ways of asking an agent to add outbound webhooks and VIP waitlist promotion to the Event Sign-up & Waitlist Service built across Part I.

**The empty prompt:**

> "Add VIP waitlist priority and send webhooks when registrations change. Make sure it's secure and add tests."

That request looks reasonable to a human who already knows the codebase. To a stateless coding agent starting a fresh session, it leaves at least a dozen design decisions wide open:

1. Does VIP priority belong inside `WaitlistService`, inside SQL `ORDER BY` clauses, or behind a separate policy object?
2. Should the default promotion order switch to VIP immediately, or stay FIFO behind configuration?
3. What happens when a VIP attendee cancels, or when the waitlist holds only `STANDARD` registrations?
4. Should webhook delivery live in a FastAPI background task, directly inside a route handler, or behind `NotificationAdapter`?
5. Which HTTP library should be added — `httpx`, `requests`, `aiohttp`, or the Python standard library?
6. How are webhooks authenticated so downstream receivers can reject forged payloads?
7. What stops a configured webhook URL from pointing at `http://127.0.0.1` or `http://169.254.169.254/latest/meta-data/`?
8. What happens to a valid seat booking if the downstream webhook times out or returns HTTP `500`?
9. Are secrets allowed in warning logs when an exception string echoes configuration details?
10. Which existing response schemas must remain untouched?

Every unanswered question becomes **intent debt**: an unspoken expectation that the agent fills with its statistical average of GitHub repositories. Sometimes that guess matches your architecture. More often, it imports `sqlite3` inside a route handler, pulls in a heavy HTTP client that bloats serverless cold starts, omits HMAC signing, or quietly swallows errors in the wrong layer.

Now compare that with the **artefact-backed prompt** used in this book's Step 2 build:

> "Work strictly from `AGENTS.md`, `docs/specs/vip-priority-and-webhooks.md`, `docs/adr/0003-webhook-delivery-and-ssrf-boundaries.md`, and `docs/diagrams/*.mmd`. Implement UC-5, UC-6, and NFR-5 through NFR-8 without modifying `WaitlistService`, `tests/test_characterisation.py`, or `pyproject.toml`. Update the mirrored diagrams and pass `ruff`, `mypy`, `pytest`, and `check_drift.py`."

The difference is not prompt magic or clever phrasing. It is **engineering preparation**. The Part I artefacts already answered the ten open questions once, in durable repository files reviewed by humans, versioned in Git, and reused by every subsequent human or agent session.

---

## 9.2 Context as Infrastructure: From Context Diagrams and ADRs to `AGENTS.md`

Traditional engineering teams often keep architecture prose inside Confluence, Notion, or slide decks that live outside the repository. Humans bookmark them once and forget them; coding agents cannot see them at all unless someone copies paragraphs into chat on every session. Moving that context into version control turns it from folklore into **infrastructure**: every branch, pull request, reviewer, and agent reads the same contract automatically at session start.

In `examples/waitlist-app/`, the root entry point for that contract is `AGENTS.md`. A good `AGENTS.md` is *not* a 2,000-line dump of every convention your company has ever debated. Overstuffed instruction files dilute attention, burn context tokens on every turn, and rot quickly. Instead, treat `AGENTS.md` as a tight index plus non-negotiable invariants (ideally under 150 lines) distilled directly from your Part I context diagram (Chapter 4), container diagram, and ADRs.

![System Context Diagram](assets/diagrams/context.svg)

Look at how the actors, boundaries, and persistence constraints in `docs/diagrams/context.mmd` translate straight into the scope section of `AGENTS.md`:

```markdown
{{#include ../../examples/waitlist-app/AGENTS.md:agents_scope}}
```

Notice what that block eliminates immediately:

- The agent knows there are exactly two inbound roles (`organiser` and `attendee`) and sees which API-key environment variable governs each.
- It learns that production runs on Vercel Python serverless functions with an ephemeral filesystem, preventing it from "helpfully" saving webhook logs or SQLite files to `/tmp` or the working directory.
- It sees an explicit **out-of-scope** boundary, stopping speculative refactors into payments, SSO, or unrelated ebook chapters.

Scope alone, however, only tells an agent *what* the system does. Your ADRs supply the *why* behind structural rules so the agent does not undo past decisions during a refactor. ADR 0001 explains why persistence sits behind `EventRepository`; ADR 0002 explains why promotion policies live behind `PromotionStrategy`; ADR 0003 explains why webhook delivery uses an injectable transport with SSRF validation and fail-open timeouts. In `AGENTS.md`, those decisions crystallise into eight short, verifiable invariants:

```markdown
{{#include ../../examples/waitlist-app/AGENTS.md:agents_invariants}}
```

Each numbered rule obeys three design principles that keep `AGENTS.md` useful months after you write it:

1. **Concrete over aspirational.** "Write clean, idiomatic Python" changes nothing because every model already thinks its output is idiomatic. "Never import `sqlite3` or `psycopg` in `api/`, `services/`, or `domain/`" is binary — a reviewer or linter can enforce it in seconds.
2. **Traceable to an ADR or test.** Linking invariant #1 to ADR 0001 and invariant #5 to `tests/test_characterisation.py` tells the agent *why* the rule exists and stops it from treating the rule as an arbitrary stylistic quirk to work around.
3. **Paired with exact verification commands.** Ending `AGENTS.md` with the exact `ruff`, `mypy`, `pytest`, and `check_drift.py` commands removes guesswork about how the repository defines "done".

> **Snapshot (2026-12): Tool-specific instruction files.** Most major coding agents now read a repository-root `AGENTS.md` directly or support a thin pointer file (such as `CLAUDE.md`, `.cursor/rules/`, or `.github/copilot-instructions.md`). Keep the canonical engineering rules in one tool-neutral `AGENTS.md` and let vendor-specific config files simply point to it rather than duplicating rules across three drifting copies.

### What belongs in `AGENTS.md` — and what does not

The fastest way to ruin an instruction file is to turn it into a dumping ground for every grievance voiced during sprint retrospectives. Each line in `AGENTS.md` competes for the model's attention on every single turn — even when you are editing a completely unrelated file. Use this filter before adding a line:

| Belongs in `AGENTS.md` | Belongs somewhere else |
|---|---|
| System actors, external boundaries, and out-of-scope features | Formatting rules (`ruff`, `black`, `prettier` enforce these deterministically) |
| Architectural invariants tied to ADRs ("data access only via `EventRepository`") | Long feature specifications (put in `docs/specs/<feature>.md`, loaded only when needed) |
| Non-negotiable security boundaries (SSRF, constant-time auth, secret hygiene) | API keys, staging URLs, or credentials (never commit secrets into context files) |
| Exact verification commands (`ruff`, `mypy`, `pytest`, `check_drift.py`) | Historical post-mortems and rationale essays (put in `docs/adr/` or `docs/telemetry/`) |
| Negative regression boundaries (`tests/test_characterisation.py`) | Generic coding advice ("write clean code", "follow SOLID", "add good comments") |

Think of `AGENTS.md` as **progressive disclosure**: it gives every session the narrow set of facts that apply to *every* task, plus a concise map pointing to deeper specs, ADRs, and Mermaid diagrams so the agent loads only the files relevant to the current change.

### Single service vs. monorepo layering

In a small standalone service, a single root `AGENTS.md` is enough. In a monorepo — like the repository hosting this very book alongside `examples/waitlist-app/` — scope instructions hierarchically: keep repository-wide rules (licence boundaries, commit conventions, global CI) at the repo root, and place service-specific boundaries (`EventRepository`, Vercel persistence rules, Python test commands) in `examples/waitlist-app/AGENTS.md`. That stops prose-editing tasks from tripping over FastAPI conventions and keeps backend tasks focused strictly on application invariants.

---

## 9.3 Machine-Readable Architecture: Mermaid UML in `docs/`

A PNG exported from Miro or Lucidchart is nearly useless inside an engineering repository. You cannot diff it in a pull request, grep it for a method name, validate it in CI, or expect a text-first coding agent to parse subtle arrow labels accurately. By contrast, a Mermaid `.mmd` file committed under `docs/diagrams/` is plain text with high structural density: it costs only a few hundred tokens, renders for human readers in GitHub and ebook builds, and parses in both language models and static verification scripts.

Three Part I diagrams earn disproportionate leverage when passed to an agent:

### 1. Container views (`c4-containers.mmd`) — where does the new code live?

Before touching code, an agent must decide which layer owns a new concern. The C4 Level 2 container diagram shows that HTTP handling, orchestration, persistence adapters, and notification adapters occupy distinct boxes connected by explicit port protocols.

![Container Diagram](assets/diagrams/c4-containers.svg)

When the Step 2 spec asks for signed outbound webhooks, the container diagram leaves only one valid location: a new adapter behind `NotificationObserver` / `NotificationAdapter`, wired inside `factory.py`, leaving `WaitlistService` and FastAPI routes untouched.

### 2. State diagrams (`waitlist-state.mmd`) — which transitions are legal?

Concurrency bugs and silent lifecycle regressions flourish when state rules exist only inside scattered `if` statements. Our Mermaid `stateDiagram-v2` encodes both lifecycles side by side:

![Event and Registration State Diagram](assets/diagrams/waitlist-state.svg)

Reading that diagram alongside `src/waitlist_app/domain/models.py` immediately prevents an agent from inventing illegal shortcuts, such as moving a `CONFIRMED` registration back to `WAITLISTED`, reopening a `CANCELLED` event, or skipping `PROMOTED` and overwriting a waitlisted record directly to `CONFIRMED`.

### 3. Sequence diagrams (`signup-sequence.mmd`) — in what order do side effects happen?

Ordering matters enormously in booking and waitlist workflows. Should the idempotency check run before or after checking `email` uniqueness? Should `count_active_seats()` happen before saving the new registration? When a confirmed attendee cancels, does the promotion notification fire before or after releasing the seat state?

![Sign-up and Promotion Sequence Diagram](assets/diagrams/signup-sequence.svg)

A 35-line Mermaid sequence diagram answers every ordering question without a wall of prose. Better yet, every message arrow in `signup-sequence.mmd` names an actual repository method (`get_registration_by_idempotency_key`, `count_active_seats`, `list_waitlisted_registrations`, `select_next`, `notify`). That lexical alignment lets an agent map diagram arrows directly onto Python call sites, and lets a reviewer spot ordering mismatches visually during PR review.

### Single-source diagrams across code and documentation

Notice a subtle repo discipline we enforced in Step 0 and Step 1: every `.mmd` file lives canonically in `diagrams/` and is mirrored identically in `examples/waitlist-app/docs/diagrams/`. In your own standalone service repository, you only need one folder (`docs/diagrams/`). In a multi-package monorepo or book repository where rendered SVG/PDF assets are built centrally, automated mirror parity ensures an agent reading `docs/diagrams/` never sees a stale diagram while the published book shows a newer one.

### Comparing wiki PNGs against repository `.mmd` files in PR review

| Dimension | Wiki PNG / Whiteboard Screenshot | Repo-Committed Mermaid (`.mmd`) |
|---|---|---|
| **Diffability in PRs** | Binary blob — reviewers cannot see which arrow changed | Plain text — line-by-line Git diff right beside the Python change |
| **Agent readability** | Poor or ignored; consumes vision tokens and risks misreading labels | Native text; exact method and status names parsed reliably |
| **Automated drift checks** | Impossible without brittle OCR | Trivial AST check comparing enum/protocol names against diagram text |
| **Version alignment** | One live wiki page covering past, present, and proposed states | Matched strictly to each branch, pull request, and release tag |
| **Context cost** | Large image payload or external link the agent cannot fetch | ~150–400 tokens per diagram; high structural signal per token |

Keep diagrams lean. If a sequence diagram exceeds roughly 12 participants or 60 lines, split it by workflow (`signup-sequence.mmd`, `cancellation-sequence.mmd`) rather than cramming every edge case into one unreadable wall of arrows. Clarity helps both human eyes and model context windows identically.

---

## 9.4 Patterns as Enforceable Guardrails

Part I Chapter 6 introduced design patterns — `Repository`, `Adapter`, `Strategy`, `Observer`, and `Factory` — as tools for managing change and isolating volatile dependencies. In an agentic workflow, those same patterns gain a second job: **they constrain the blast radius of generated code**.

When a codebase lacks clean seams, asking an agent for a small feature forces it to open and edit your largest central modules. Every extra line touched inside a 600-line service function increases merge conflicts, raises cognitive load for reviewers, and invites unintended regressions in unrelated workflows. When clean `Protocol` ports exist, a feature becomes *additive*: you write a new class implementing a narrow contract, wire it in one composition root (`factory.py`), and leave the core domain untouched.

### Persistence boundary: `EventRepository`

This single `Protocol` is the backbone of ADR 0001 and invariant #1:

```python
{{#include ../../examples/waitlist-app/src/waitlist_app/ports/repositories.py:event_repository_port}}
```

Because `WaitlistService` depends strictly on those eight methods, agents can add tests using `InMemoryEventRepository`, verify SQL behaviour using `SQLiteEventRepository`, and deploy to Vercel using `PostgresEventRepository` without rewriting a line of booking logic. Just as importantly, the port's contract test suite (`tests/test_repository_contract.py`) runs identically against every local adapter, acting as a behavioural fence around future implementations.

### Policy boundary: `VipPriorityPromotionStrategy`

In Step 2, adding VIP priority waitlist promotion required *zero* edits to `WaitlistService.cancel_registration()`. Because `PromotionStrategy` already defined a one-method seam (`select_next(waitlisted) -> Registration | None`), the entire new policy fits in sixteen lines:

```python
{{#include ../../examples/waitlist-app/src/waitlist_app/domain/strategies.py:vip_promotion_strategy}}
```

Look closely at the sort key:
`(0 if reg.tier == AttendeeTier.VIP else 1, reg.seq if reg.seq is not None else float("inf"), reg.created_at, reg.id)`.

Every requirement of UC-5 is auditable at a glance:

- `VIP` registrations always sort ahead of `STANDARD` registrations (`0 < 1`).
- Ties within the same tier preserve deterministic FIFO insertion order via monotonic `seq`.
- Fallback to `created_at` and `id` guarantees total ordering even in unit tests constructed without database sequences.
- An empty waitlist returns `None` without throwing `ValueError` from `min()`.

### Integration boundary: `WebhookNotificationAdapter`

Adding signed outbound webhooks used the exact same seam strategy. `WaitlistService` already emitted immutable `NotificationEvent` records to `NotificationObserver` subscribers; `AdapterNotificationObserver` already delegated to any `NotificationAdapter`. The new webhook logic therefore lives entirely inside a dedicated, stdlib-only adapter module:

```python
{{#include ../../examples/waitlist-app/src/waitlist_app/adapters/webhook.py:webhook_adapter}}
```

Notice how clean the **testability seam** is inside `__init__`: `transport: WebhookTransport | None = None`. Instead of monkeypatching low-level sockets across dozens of tests, unit tests pass a tiny four-line fake transport callable that captures `(url, body, headers, timeout)` and returns an HTTP status code or raises `TimeoutError`. That single design choice keeps all 90 tests deterministic, offline, and under three seconds.

### How the class diagram ties the seams together

With UC-5 and UC-6 implemented, `domain-class.mmd` updates to reflect every concrete implementation hanging off the Part I protocols:

![Updated Domain Class Diagram](assets/diagrams/domain-class.svg)

In traditional teams, design patterns sometimes feel like premature abstraction when a service only has one database or one sorting rule. In agentic engineering, those lightweight `Protocol` seams pay back their modest boilerplate cost on the very first feature iteration: you can delegate a high-risk integration (like outbound HTTP webhooks) to an agent with confidence that it cannot quietly corrupt booking state or couple your API routes to a third-party SDK.

### Four anti-patterns that erase agentic guardrails

Conversely, certain everyday codebase habits quietly undermine even the best `AGENTS.md`:

- **God services and fat route handlers.** When validation, SQL queries, state transitions, and HTTP calls live in one 400-line endpoint, every prompt forces the agent to edit the entire critical path at once.
- **Untyped `dict[str, Any]` payloads.** Loose dictionaries strip away the feedback loop that `mypy` and Pydantic provide. Agents invent misspelled keys (`eventId` vs. `event_id`) that pass review visually and blow up at runtime.
- **Hidden module-level state and implicit globals.** Importing a global database connection or reading `os.environ` inside domain functions prevents offline testing and encourages monkeypatch-heavy test suites that miss real client quirks.
- **Leaking persistence rows straight into HTTP responses.** Coupling database schemas directly to API JSON means every internal column tweak breaks external consumers, and breaks `tests/test_characterisation.py`.

You do not need enterprise architecture layers to avoid these traps. A clean dataclass or Pydantic model, a `Protocol` at each volatile boundary (storage, policy, outbound HTTP), and one `factory.py` composition root give both humans and agents 90% of the safety at 10% of the ceremony.

---

## 9.5 Spec-Driven Development: Use Cases and NFRs as Acceptance Oracles

For decades, software teams treated code as the real source of truth and specifications as temporary scaffolding to discard after sprint planning. That habit made pragmatic sense when writing code was slow and expensive: keeping prose docs synchronised felt like double entry.

AI coding agents invert that economics. Writing implementation code is now cheap and fast; deciding *exactly what should be built* and verifying *that it actually satisfies every edge case* is the scarce bottleneck. **Spec-driven development (SDD)** leans into that inversion: the specification becomes the durable, versioned asset reviewed by humans before generation begins, and the implementation code becomes a replaceable output tested against that spec.

A working spec for an agent looks very different from a vague Jira ticket. It borrows directly from the structured use-case and NFR templates you learned in Chapter 3, tightening every section into unambiguous acceptance criteria. In `docs/specs/vip-priority-and-webhooks.md`, four habits did the heavy lifting:

### 1. Explicit preconditions, main flows, and fallback rules
Rather than writing "promote VIPs first", UC-5 specifies the exact tie-breaker order (`seq`, `created_at`, `id`), the fallback when no VIP is waiting, the empty-waitlist return value (`None`), the environment variable name (`PROMOTION_STRATEGY`), its default (`"fifo"`), and the exact failure mode on invalid values (`ValueError`).

### 2. NFRs as first-class security and reliability constraints
If you omit NFRs from a spec, coding agents optimise for the happy path. That is why naive webhook implementations routinely ship with three classic defects:

- **No SSRF protection:** accepting `http://169.254.169.254/` or resolving internal RFC 1918 addresses.
- **No integrity signature:** sending unsigned JSON bodies that any attacker can spoof.
- **Fragile failure coupling:** letting a 502 error or timeout from a marketing webhook raise an unhandled exception and fail an attendee's valid seat registration.

Writing **NFR-5 (SSRF defence)**, **NFR-6 (HMAC-SHA256 signing)**, **NFR-7 (fault isolation)**, and **NFR-8 (secret hygiene)** directly into the spec table forced every one of those requirements into both the implementation and the test suite from the first commit.

### 3. Locked regression boundaries (`tests/test_characterisation.py`)
Specifying what *must* happen is only half the contract; specifying what *must not change* prevents collateral damage. Explicitly forbidding edits to `tests/test_characterisation.py` and `WaitlistService` gives the agent clear negative constraints and gives your code reviewer an instant `git diff` sanity check.

### 4. Built-in traceability to verification
Every row of the spec's traceability matrix maps a requirement ID (`UC-5`, `UC-6`, `NFR-5..NFR-8`) to its target module and test file. When a reviewer opens the pull request, they do not have to guess whether an NFR was quietly skipped — they verify the matching test function exists and asserts the real behaviour.

A useful rule of thumb when writing specs for agents: **if you would feel annoyed writing a PR review comment catching a mistake, put that rule in the spec before launching the agent.**

### Right-sizing spec-driven development

Spec-driven development is not an excuse to resurrect 40-page Waterfall Word documents. Match specification depth to the risk and lifespan of the change:

| Change type | Minimum durable artefact | When to skip heavy specs |
|---|---|---|
| **Throwaway prototype or spike** | Two-line prompt + explicit "delete branch after demo" | No spec, no ADR — move fast and discard |
| **Contained bug fix** | Failing regression test first + 2-sentence root-cause note | Full use-case template is overkill when the bug is clear |
| **Internal refactor behind green tests** | `tests/test_characterisation.py` + scope boundary in prompt | Do not write new UC docs when observable behaviour stays identical |
| **New feature touching state, API, or external I/O** | Short spec (UC + NFRs + traceability) + updated `.mmd` + ADR if structural | Never skip NFRs on auth, persistence, money, or outbound network calls |

The goal is proportional rigour: keep the ceremony near zero on low-risk experiments so teams actually invest real care in the specs that protect production systems.

---

## 9.6 Walking Through the Running Example: VIP Priority & Webhooks (Tag `ch09`)

Good engineering books show real builds, warts included, not sanitised demos where everything passes magically on the first keystroke. Here is the exact, factual record from running our Step 2 agentic feature build on branch `feat/vip-priority-webhooks` (PR #1, committed log at `examples/waitlist-app/docs/telemetry/step2-vip-webhooks-run.md`).

### Setup and constraints
A fresh, isolated coding subagent (`Waitlist Feature Agent`) was started with zero pre-written implementation code and told to read only:

- `examples/waitlist-app/AGENTS.md`
- `examples/waitlist-app/docs/specs/vip-priority-and-webhooks.md`
- `examples/waitlist-app/docs/adr/0003-webhook-delivery-and-ssrf-boundaries.md`
- `examples/waitlist-app/docs/diagrams/*.mmd`

### Measured build numbers

| Metric | Value (verified from Git & tool output) |
|---|---|
| Agent start → completion | `10:22:56` → `10:26:17` (**3 min 21 s** wall time) |
| Existing tracked files modified | 6 files (`+131 / -11` lines) |
| New files created | `adapters/webhook.py` (217 lines after review fix), `tests/test_vip_and_webhooks.py` (619 lines after review test) |
| Guarded files touched | **0** (`WaitlistService`, `tests/test_characterisation.py`, `pyproject.toml` unchanged) |
| Test suite count | **43 → 89** after agent run (**+46** tests); **→ 90** after human review fix |
| Automated checks on pass 1 | `pytest`: passed (89/89); `ruff`: **6 issues**; `mypy`: **1 error**; `check_drift.py`: passed |
| Final verified suite | `ruff`: clean; `mypy`: 0 errors (25 files); `pytest`: **90 passed**; `check_drift.py`: passed |

*(Token counts are intentionally omitted because the subagent runtime does not expose raw billing telemetry. Never invent precision you cannot measure.)*

### What the Part I artefacts got right immediately
Because `AGENTS.md`, the ADR, and the diagrams constrained the design tightly, the agent delivered several subtle details correctly on its very first pass:

- It honoured every seam — `WaitlistService` and all FastAPI routes stayed completely untouched.
- It added zero runtime dependencies, keeping Vercel cold starts lean.
- It explicitly rejected **IPv4-mapped IPv6 addresses** (such as `::ffff:127.0.0.1`), mixed DNS answers containing both a public and a private IP, and `*.localhost` hostnames.
- It logged `exc.__class__.__name__` instead of raw transport exception text, preventing secrets echoed inside exception strings from leaking into logs (NFR-8).
- It preserved existing `# ANCHOR:` markers and updated both copies of `domain-class.mmd` and `c4-containers.mmd` in sync so `check_drift.py` passed immediately.

### What automated checks and human review caught
Even with a tight spec and strong static checks, the run reinforced why human review and deterministic CI remain non-negotiable:

1. **Automated linter and type checks caught 7 small defects on pass 1.** `ruff` flagged one nested `if` (`SIM102`), four line-length violations (`E501`), and an unsorted import block (`I001`). `mypy` flagged one unused `# type: ignore[attr-defined]`. The agent resolved all seven before handing the branch back.
2. **Human security review caught a real redirect-based SSRF bypass (NFR-5).** The agent's `_default_transport()` used `urllib.request.urlopen()` directly. By default, Python's `urllib` automatically follows HTTP `301`, `302`, `303`, `307`, and `308` redirects! A malicious public HTTPS endpoint could pass `validate_webhook_url()` and then respond with `302 Found` pointing at `http://169.254.169.254/latest/meta-data/`, bypassing the entire SSRF guard on the second hop.

   The fix was small and decisive — disabling automatic redirects with a custom `HTTPRedirectHandler` and adding a dedicated unit test (`test_no_redirect_handler_blocks_ssrf_redirects`) so `3xx` responses return directly to `send()` and get logged as non-2xx warnings:

   ```python
   class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
       def redirect_request(
           self, req, fp, code, msg, headers, newurl
       ) -> urllib.request.Request | None:
           return None
   ```

   Notice *why* the spec's unit tests did not catch that gap on pass 1: the offline fake `transport` callable tested `validate_webhook_url()` directly, while `_default_transport()` was tested with a monkeypatched `urlopen`. That is a classic blind spot when reading green test suites — **unit tests can prove your validation logic works while leaving the real HTTP client's default behaviour untested.**

3. **Human verification caught an arithmetic slip in the agent's summary.** The subagent's prose report claimed it added *"52 new test cases"*, whereas `pytest` actually grew from **43** tests on `main` to **89** tests (**+46**, likely confusing parametrised cases or edited lines with collected items). Treat agent-authored PR descriptions as *claims to verify against tool output*, never as ground truth.

That three-item balance sheet is the real story of Part II: good artefacts did not eliminate engineering judgment — they moved the agent past boilerplate and basic wiring in three and a half minutes so human attention could focus noticeably on a real second-hop SSRF vulnerability instead of arguing about where to put a file.

---

## 9.7 Preventing Spec and Diagram Drift

Every team that starts writing `AGENTS.md`, specs, and Mermaid diagrams faces the same sceptical question six months later: *"How do we stop these files from going stale?"*

Outdated context is actually worse than missing context. If an agent reads a diagram that still depicts a removed queue or an `AGENTS.md` pointing at a renamed module, it will confidently generate code against the ghost architecture. You prevent drift not with heroic discipline, but with **lightweight mechanical checks in CI** — treating documentation like code.

Three mechanisms keep `examples/waitlist-app/` honest without slowing teams down:

### 1. Executable drift checks (`scripts/check_drift.py`)
A 120-line stdlib Python script runs inside GitHub Actions on every push and pull request. Its core parses your live Python source via `ast` — no imports, no database, sub-second execution, and asserts that every `EventStatus` and `RegistrationStatus` member appears in `waitlist-state.mmd` and every public method of `EventRepository` and `PromotionStrategy` appears in `domain-class.mmd`:

```python
{{#include ../../scripts/check_drift.py:check_drift_core}}
```

The same script also verifies that every backticked `docs/...` path inside `AGENTS.md` actually exists on disk and that mirrored Mermaid diagrams stay byte-for-byte identical. If someone renames `select_next()` or adds an `EXPIRED` event status without updating the state diagram, CI fails loudly before merge.

### 2. Pull request definition of done
Pair automated checks with a three-line review habit for every PR:

- Did this change alter a state transition, port method, environment variable, or external boundary? Update the `.mmd` file or ADR in **the same commit**, never in a "docs later" ticket.
- Did an agent misunderstand a subtle rule during implementation? Promote that rule into `AGENTS.md`, a spec NFR, or a contract test — *not* just a one-off chat message.
- Keep `AGENTS.md` under a hard **size budget** (roughly 150 lines). Whenever you add a rule, ask whether a linter (`ruff`), type check (`mypy`), or test can enforce it instead; deterministic checks beat prose instructions every time.

### 3. Separating timeless specs from disposable logs
Not every markdown file deserves eternal maintenance. Keep a crisp boundary:

- **Living documents** (`AGENTS.md`, `docs/diagrams/*.mmd`, `docs/specs/<active>.md`) describe the system *as it is today* and must pass `check_drift.py`.
- **Immutable records** (`docs/adr/NNNN-*.md`, `docs/telemetry/*.md`) capture *point-in-time decisions and runs*. Never quietly rewrite an old ADR to match a new architecture; supersede it with a new ADR so future humans and agents can read *why* the design evolved.

### Three common failure modes of context maintenance

Even teams that adopt `AGENTS.md` and CI drift checks can stumble into subtle maintenance traps over time:

1. **Stale negative rules.** Adding "do not touch module X while migration Y is underway" and forgetting to delete that sentence six months after migration Y finishes. Future agents obediently work *around* clean code and create awkward duplication. Put an expiry condition or ticket reference next to any temporary ban.
2. **Spec/code ping-pong.** Letting an agent "fix" a failing acceptance test by loosening the spec instead of fixing the code. Require explicit human sign-off on diffs touching `docs/specs/` or `tests/test_characterisation.py` (we return to agent-proof test suites in Chapter 11).
3. **Rule inflation.** Solving every one-off mistake by appending another paragraph to `AGENTS.md`. Review `AGENTS.md` quarterly and prune rules that have been promoted into `ruff`, `mypy`, `pytest`, or `check_drift.py`.

| Artefact | Drift check mechanism | Owner / trigger |
|---|---|---|
| `AGENTS.md` doc links & size | `scripts/check_drift.py` in CI (< 150 lines) | PR author + quarterly prune |
| `waitlist-state.mmd` & `domain-class.mmd` | AST enum & `Protocol` method check + mirror hash | Same commit as code change |
| `docs/specs/*.md` | Traceability check against `tests/` during PR review | Feature lead / reviewer |
| `docs/adr/NNNN-*.md` | Immutable once `Accepted`; superseded by new ADR | Tech lead on structural change |

---

## 9.8 Try This

Spend 15–20 minutes applying Part II to one service you actively maintain:

1. **Draft a 60-line `AGENTS.md` from what you already know.** Include only four sections: Scope & Boundaries (actors, datastores, out-of-scope items), 5–8 Non-Negotiable Invariants (concrete rules, not "write clean code"), a short Repo Map pointing to existing specs/diagrams, and the exact copy-pasteable lint, type-check, and test commands.
2. **Convert one hot-path diagram into Mermaid in `docs/diagrams/`.** Pick the flow that causes the most PR review comments (typically a state lifecycle or a multi-service sequence) and express it as plain-text `.mmd`. Ask a colleague (or an agent) to trace one edge case purely from the diagram and fix whatever ambiguity trips them up.
3. **Write one 10-line AST drift check.** Take the script excerpt in §9.7 and adapt it to assert that your most important enum or public `Protocol` / interface matches its diagram or OpenAPI doc. Hook it into CI so drift breaks the build immediately instead of quietly misleading future agents.
4. **Run a controlled "empty prompt vs. artefact prompt" comparison.** On a small, non-critical feature branch, describe the task in two sentences to your coding agent and note which assumptions it gets wrong. Discard the branch, put those missing decisions into a short spec with explicit NFRs, re-run the agent, and review the difference in diff size and review comments.

In Part III, we step back from individual repository artefacts to the wider operating model around them: how vibe coding diverges from disciplined agentic engineering (Chapter 10), how harnesses and factory loops keep autonomous agents safe and honest (Chapter 11), how the five core SDLC loops change day to day (Chapter 12), and how the economics and metrics work when rolling this out to a real team (Chapter 13).
