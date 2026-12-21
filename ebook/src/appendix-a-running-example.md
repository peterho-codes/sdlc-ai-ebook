# Appendix A. The Running Example, Built Twice

Every concept in this book is anchored to a single working codebase: the **Event Sign-up & Waitlist Service** under `examples/waitlist-app/`. Rather than inventing a fresh throwaway snippet for every chapter, we built the service once by hand using traditional SDLC artefacts in Part I (`ch03`–`ch08`), then extended it once using an isolated coding agent working strictly from those artefacts in Part II (`ch09`, PR #1).

That structure turns the repository into a controlled comparison. You can inspect every specification, architecture decision record (ADR), Mermaid diagram, Python module, test suite, git tag, and deployment fix — including the mistakes we caught after the agent reported success.

This appendix provides five practical references: an architecture and repository walkthrough (`A.1`), the milestone tag map (`A.2`), a comparison of the human Part I baseline against the agentic Step 2 build (`A.3`), a post-mortem of real failure modes and catches (`A.4`), and local reproduction plus managed Neon Postgres setup (`A.5`–`A.6`).

> **Licence boundary.** Ebook prose, figures, diagrams, and adapted templates are licensed under **CC BY-SA 4.0** (`LICENSE-PROSE.md`, `NOTICE.md`). Companion code in `examples/waitlist-app/` is separately licensed under the **MIT Licence** (`examples/waitlist-app/LICENSE`), so you can reuse or fork the backend inside proprietary services without share-alike obligations on your application.

---

## A.1 End-to-End Architecture and Repository Walkthrough

The Event Sign-up & Waitlist Service solves a narrow, familiar domain problem: organisers create fixed-capacity events and open them for booking; attendees register, land on a waitlist once seats fill up, and cancel registrations; cancelling a seat automatically promotes the next waitlisted attendee and emits structured notifications.

It is intentionally small — **1,586 lines** of application Python across 19 files under `src/` and **1,109 lines** of tests across 6 files under `tests/` at `main` — so a practitioner can read the entire system in one sitting without wading through enterprise scaffolding. Yet it still hits the exact failure modes that break toy examples: double-booking, retry storms, ephemeral serverless filesystems, role-based authorisation, SQL injection boundaries, and server-side request forgery (SSRF) on outbound webhooks.

### Repository layout

```text
examples/waitlist-app/
  .python-version         # Python 3.12 pin for Vercel
  AGENTS.md               # Agent scope & 8 invariants
  LICENSE, README.md
  pyproject.toml, uv.lock
  vercel.json             # Minimal schema (no catch-all rewrites)
  api/index.py            # Vercel ASGI entrypoint + src/ bootstrap
  docs/
    adr/                  # 0001 persistence, 0002 strategy/idempotency, 0003 webhooks/SSRF
    diagrams/             # 7 byte-for-byte mirrors of root diagrams/*.mmd
    specs/                # event-signup-waitlist.md, vip-priority-and-webhooks.md
    telemetry/            # step2-vip-webhooks-run.md
  src/waitlist_app/
    factory.py            # Single composition root
    domain/               # models.py, strategies.py, exceptions.py
    ports/                # repositories.py, notifications.py
    services/             # waitlist_service.py (zero SQL/HTTP)
    adapters/             # memory_repo, sqlite_repo, postgres_repo, notifications, webhook
    api/app.py            # FastAPI app, X-API-Key auth, 7 routes
  tests/                  # 6 suites, 90 collected tests (1,109 lines)
```

Notice the strict separation of concerns. `docs/diagrams/*.mmd` is mirrored byte-for-byte (modulo CRLF/LF normalisation) from the canonical sources in root `diagrams/*.mmd` and checked by `scripts/check_drift.py`. When `scripts/build_book.py` compiles the book, it renders those `.mmd` files to SVG (HTML/EPUB) and PDF (LaTeX), keeping prose, diagrams, and code locked together.

![Container Architecture for the Event Sign-up and Waitlist Service](assets/diagrams/c4-containers.svg)

### Layer-by-layer design

The backend applies five classic patterns behind Python `typing.Protocol` boundaries rather than heavy inheritance hierarchies:

- **`domain/` — Entities, state rules, and policies.** `models.py` defines `Event`, `Registration`, `EventStatus` (`DRAFT`, `OPEN`, `FULL`, `CANCELLED`), `RegistrationStatus` (`CONFIRMED`, `WAITLISTED`, `PROMOTED`, `CANCELLED`), and `AttendeeTier` (`STANDARD`, `VIP`). `strategies.py` declares the `PromotionStrategy` protocol with two implementations: `FifoPromotionStrategy` (the v1 default) and `VipPriorityPromotionStrategy` (added in Step 2). `exceptions.py` defines typed domain failures (`AuthenticationError`, `ForbiddenError`, `NotFoundError`, `InvalidStateTransitionError`, `DuplicateRegistrationError`, `ValidationError`) so the service never imports FastAPI.
- **`ports/` — Narrow structural interfaces.** `EventRepository` in `repositories.py` exposes eight public methods (`save_event`, `get_event`, `save_registration`, `get_registration`, `get_registration_by_idempotency_key`, `get_active_registration_by_email`, `count_active_seats`, and `list_waitlisted_registrations`). `notifications.py` declares the frozen `NotificationEvent` dataclass, the seven `NotificationEventType` members, and the `NotificationObserver` and `NotificationAdapter` protocols.
- **`services/` — Framework-free orchestration.** `WaitlistService` coordinates use cases UC-1 through UC-4: checking idempotency keys before duplicate-email or capacity checks, enforcing state transitions, calling `PromotionStrategy.select_next()` on seat cancellation, and broadcasting `NotificationEvent` records to every attached observer. It contains zero SQL and zero outbound HTTP calls.
- **`adapters/` — Swappable infrastructure.** Persistence ships with three adapters behind `EventRepository`: `InMemoryEventRepository` for fast unit runs, `SQLiteEventRepository` for local persistence, and `PostgresEventRepository` for Vercel production. Notification delivery ships with `ConsoleNotificationAdapter`, `AdapterNotificationObserver`, `InMemoryNotificationSpy`, and `WebhookNotificationAdapter`. Crucially, `PostgresEventRepository` imports `psycopg` lazily inside `__init__`, so local development and CI do not require native database binaries unless you opt into the `postgres` extra.
- **`factory.py` — Single composition root.** Every environment variable selecting an adapter or strategy is resolved in one file: `create_repository()`, `create_promotion_strategy()`, `create_observers()`, and `create_waitlist_service()`. Neither routes nor services inspect `STORAGE_BACKEND`, `PROMOTION_STRATEGY`, or `WEBHOOK_URL`.
- **`api/app.py` — Thin HTTP transport.** `create_app(service=None)` builds the FastAPI application, registers exception handlers translating domain errors into `401`, `403`, `404`, `409`, and `422` JSON responses, verifies `X-API-Key` using constant-time `hmac.compare_digest`, and mounts seven routes.

![Domain Classes and Port Protocols](assets/diagrams/domain-class.svg)

### HTTP API surface

| Method & Path | Access Rule | Request / Header | Success Status | Key Error Codes |
|---|---|---|---|---|
| `GET /health` | Public | None | `200 OK` | — |
| `POST /events` | Organiser | `title`, `capacity` (1–100,000) | `201 Created` | `401`, `403`, `422` |
| `GET /events/{event_id}` | Authenticated | `X-API-Key` | `200 OK` | `401`, `404` |
| `POST /events/{event_id}/open` | Organiser | `X-API-Key` | `200 OK` | `401`, `403`, `404`, `409` |
| `POST /events/{event_id}/cancel` | Organiser | `X-API-Key` | `200 OK` | `401`, `403`, `404`, `409` |
| `POST /events/{event_id}/registrations` | Authenticated | `attendee_name`, `email`, optional `tier`, optional `Idempotency-Key` | `201 Created` (`200 OK` on replay) | `401`, `404`, `409`, `422` |
| `DELETE /events/{event_id}/registrations/{registration_id}` | Authenticated | `X-API-Key` | `200 OK` | `401`, `404`, `409` |

### Intentionally lean dependencies

Runtime dependencies in `examples/waitlist-app/pyproject.toml` are restricted to `fastapi>=0.115.0`, `pydantic>=2.9.0`, and `uvicorn>=0.32.0`, with `postgres = ["psycopg[binary]>=3.2.0"]` as an optional extra and `httpx`, `mypy`, `pytest`, and `ruff` under `[dependency-groups]`. Step 2 added zero new dependencies: `WebhookNotificationAdapter` uses only the Python 3.12 standard library (`urllib.request`, `urllib.parse`, `ipaddress`, `socket`, `hmac`, `hashlib`, `json`, `logging`).

---

## A.2 Milestone Tag Map (`ch03`–`ch09`)

Every chapter milestone in the running example is pinned by an annotated git tag. You can walk the repository forward one chapter at a time and watch documentation crystallise into architecture, code, tests, deployment configuration, and finally agent-generated features.

| Tag | Commit SHA | Commit Subject | Key Artefacts Added | `pytest` Count |
|---|---|---|---|---:|
| `ch03` | `1b68c34` | `docs(ch03): add waitlist-app specification, use cases, MoSCoW, and NFRs` | `LICENSE`, `README.md`, `docs/specs/event-signup-waitlist.md` (3 files, +168 lines) | `0` |
| `ch04` | `14d0f2e` | `docs(ch04): add context/C4 Mermaid diagrams and architecture ADRs` | `context.mmd`, `c4-containers.mmd` (root + mirrors), ADR-0001, ADR-0002 (6 files, +118 lines) | `0` |
| `ch05` | `58a2edd` | `docs(ch05): add UML state, sequence, and class diagrams in Mermaid` | `domain-class.mmd`, `signup-sequence.mmd`, `waitlist-state.mmd` (root + mirrors) (6 files, +244 lines) | `0` |
| `ch06` | `5a6b8cb` | `feat(ch06): implement FastAPI waitlist service with Repository, Adapter, Strategy, Observer, Factory` | `pyproject.toml` (+56) and 18 `src/waitlist_app/` files (+1,308 lines; 1,364 total) | `0` |
| `ch07` | `506e8e5` | `test(ch07): add boundary, contract, acceptance, API, and AppSec baseline tests` | `test_api.py`, `test_repository_contract.py`, `test_state_machine.py`, `test_waitlist_service.py` (4 files, +432 lines) | `42` |
| `ch08` | `0248345` | `chore(ch08): sort imports for ruff and commit uv.lock` | Follows `9fb1ee1` (`api/index.py`, `vercel.json`, `test_characterisation.py`, +72 lines); sorts imports in `waitlist_service.py` (+5/-2) and commits `uv.lock` (+747 lines) | `43` |
| `ch09` | `3f08f80` | `Merge pull request #1 from peterho-codes/feat/vip-priority-webhooks` | Merges `b0ebc1e` onto `f7c9ff1`: `VipPriorityPromotionStrategy`, `WebhookNotificationAdapter`, factory wiring, diagram updates, `test_vip_and_webhooks.py`, telemetry log | `90` |

### Exact test-count progression

Because `pytest` expands `@pytest.mark.parametrize` cases, the collected totals break down as follows:

- **At `ch07` (`42` tests):** `test_api.py` (5) + `test_repository_contract.py` (4: two contract tests parametrised across `memory` and `sqlite`) + `test_state_machine.py` (27: capacity boundaries, blank title, valid/invalid event and registration transitions, invalid emails) + `test_waitlist_service.py` (6).
- **At `ch08` (`43` tests):** adds `test_characterisation.py` (1), locking the exact JSON field sets returned by `POST /events` and `POST /events/{id}/registrations` before any agent touches the codebase.
- **At `ch09` (`90` tests):** adds `test_vip_and_webhooks.py` (47: 46 produced by the agent on pass 1, taking the suite from `43` to `89`, plus 1 redirect-blocking SSRF test added during human review, reaching `90`).

### Notable commits between `ch08` and `ch09`

Between `ch08` (`0248345`) and `ch09` (`3f08f80`), five commits capture real tooling, deployment, and harness work: `d0c7fd4` (local portable book toolchain), `e3f654e` (`.python-version` `3.12` and `src/` `sys.path` bootstrap in `api/index.py`), `4bdffed` (Ubuntu CI Puppeteer config), `07799cf` (dropped catch-all `rewrites` from `vercel.json`), and `f7c9ff1` (`AGENTS.md`, `vip-priority-and-webhooks.md`, ADR-0003, `scripts/check_drift.py`). Commit `b0ebc1e` implements `feat/vip-priority-webhooks`, merged by PR #1 (`3f08f80`).

### Checking out any tag locally

Use detached `HEAD` for quick inspection, or create a scratch branch if you plan to run experiments:

```bash
git fetch --tags

# Inspect the pure v1 implementation before tests exist
git checkout ch06

# Or branch off ch09 so you can edit without detaching HEAD
git switch -c explore-ch09 ch09

# Compare the Part I baseline against the PR #1 agentic extension
git diff --stat f7c9ff1..ch09

# Return to main when finished
git switch main
```

When switching back to `ch07` or `ch06`, remember that `uv.lock` was first committed at `ch08` (`0248345`), and `scripts/check_drift.py` was first added at `f7c9ff1`.

---

## A.3 Built Twice: Human Baseline vs. Agentic Feature Build (PR #1)

At `f7c9ff1`, the repository already contained everything an engineer would hand to a new teammate picking up a ticket: `AGENTS.md` (system boundaries and eight non-negotiable invariants), a crisp feature spec (`vip-priority-and-webhooks.md`), an ADR documenting security and latency trade-offs (`ADR-0003`), mirrored Mermaid diagrams (`domain-class.mmd` and `c4-containers.mmd`), and a drift checker (`scripts/check_drift.py`).

We then launched an isolated coding subagent (`Waitlist Feature Agent`) with zero implementation code in the prompt and a single instruction: implement UC-5, UC-6, and NFR-5..NFR-8 strictly from those repository artefacts without modifying `WaitlistService`, `test_characterisation.py`, or `pyproject.toml`.

### Side-by-side comparison

| Dimension | Part I: Human Baseline (`ch03`–`ch08`) | Part II/III: Agentic Feature Build (Step 2, PR #1) |
|---|---|---|
| **Git range** | `de81b2c` → `0248345` (`ch08`) | `f7c9ff1` → `b0ebc1e` → merged at `3f08f80` (`ch09`) |
| **Scope** | Entire v1 service: specs, ADRs, 5 diagrams, FastAPI app, 3 repo adapters, Vercel entrypoint, tests | Two additive features: VIP priority promotion (UC-5) + signed HTTPS webhooks with SSRF defence (UC-6, NFR-5..8) |
| **Inputs provided** | Authoring from scratch across Chapters 3–8 | `AGENTS.md`, feature spec, ADR-0003, `docs/diagrams/*.mmd` (no code in prompt) |
| **Application code** | 18 Python files in `src/` at `ch06` (`1,308` lines; `+3` net import sort in `ch08`) | 1 new file (`webhook.py`, `217` lines) + 2 modified (`strategies.py` `+20/-1`, `factory.py` `+43/-4`) |
| **Tests added** | `43` collected (`490` lines across 5 test files) | `47` collected (`619` lines in `test_vip_and_webhooks.py`; `46` agent + `1` human review) |
| **Diagram updates** | Created 5 diagrams (root + mirrors) | Updated 2 diagrams (root + mirrors: `domain-class.mmd` `+31`, `c4-containers.mmd` `+3/-3`) |
| **New runtime dependencies** | 3 core (`fastapi`, `pydantic`, `uvicorn`) + optional `postgres` extra | **0** (Python 3.12 stdlib only; `pyproject.toml` untouched) |
| **Guarded files modified** | N/A (baseline author) | **0** (`waitlist_service.py`, `test_characterisation.py`, `pyproject.toml` untouched) |
| **Wall-clock time** | Not instrumented *(git commit timestamps reflect staging, not drafting effort)* | **3 min 21 s** (`2026-12-20T10:22:56+08:00` → `10:26:17+08:00`) |
| **Raw token count** | N/A | **Omitted** — subagent runtime does not expose billing telemetry |
| **Pass-1 automated gates** | Fixed manually prior to tagging (`ruff` import sort at `ch08`) | `pytest`: `89 passed`; `ruff`: **6 issues**; `mypy`: **1 error**; `check_drift.py`: passed |
| **Human review catches** | Deployment fixes (`e3f654e`, `07799cf`) caught during live Vercel rollout | Redirect-based SSRF bypass (NFR-5) + arithmetic slip ("52 new tests" vs. `+46`) |

> **Why token counts are omitted.** A disciplined engineering log never fabricates metrics it cannot read. Because the subagent runtime used for PR #1 does not expose input/output token billing telemetry, `docs/telemetry/step2-vip-webhooks-run.md` reports only directly observable figures: wall-clock timestamps, `git diff` counts, `pytest` collection totals, and exact linter/type-checker outcomes. Chapter 13 explains how to pair these engineering metrics with API billing logs when evaluating agents inside your own team.

### Exact diff accounting for PR #1 (`f7c9ff1..3f08f80`)

Running `git diff --numstat f7c9ff1..3f08f80` produces the exact file-by-file record:

| File | Status | Lines Added / Deleted | Notes |
|---|---|---:|---|
| `diagrams/c4-containers.mmd` | Modified | `+3 / -3` | Adds webhook outbound boundary |
| `examples/waitlist-app/docs/diagrams/c4-containers.mmd` | Modified | `+3 / -3` | Identical mirror |
| `diagrams/domain-class.mmd` | Modified | `+31 / -0` | Adds `VipPriorityPromotionStrategy` & `WebhookNotificationAdapter` |
| `examples/waitlist-app/docs/diagrams/domain-class.mmd` | Modified | `+31 / -0` | Identical mirror |
| `examples/waitlist-app/src/waitlist_app/domain/strategies.py` | Modified | `+20 / -1` | Adds `VipPriorityPromotionStrategy` with book anchor |
| `examples/waitlist-app/src/waitlist_app/factory.py` | Modified | `+43 / -4` | Adds `create_promotion_strategy()` & `create_observers()` |
| **Subtotal — 6 modified tracked files** | | **`+131 / -11`** | Verified directly against `git diff --numstat` |
| `examples/waitlist-app/src/waitlist_app/adapters/webhook.py` | New | `217` | `199` lines from agent + `18` lines from human redirect fix |
| `examples/waitlist-app/tests/test_vip_and_webhooks.py` | New | `619` | `604` lines from agent + `15` lines from redirect test |
| **Subtotal — 2 new code/test files** | | **`836`** | Total after human security fix |
| `examples/waitlist-app/docs/telemetry/step2-vip-webhooks-run.md` | New | `59` | Telemetry log committed after review |

Look closely at `factory.py`. The committed telemetry log (`step2-vip-webhooks-run.md`) recorded `+45 / -2` for `factory.py` even though its own headline total (`+131 / -11`) matched git; `git diff --numstat` actually reports `+43 / -4`. We kept that discrepancy visible because it illustrates a core thesis of Part III: **prose summaries drift; raw tool output is the record.**

### Why the Part I seams carried the build

The sharpest result in PR #1 is not the `3 min 21 s` clock — it is the empty diff on `waitlist_service.py`, `test_characterisation.py`, and `pyproject.toml`. Here is the entire UC-5 implementation live-included from `src/waitlist_app/domain/strategies.py`:

{{#include ../../examples/waitlist-app/src/waitlist_app/domain/strategies.py:vip_promotion_strategy}}

Twenty lines, zero side effects, and zero coupling to SQL, FastAPI, or `WaitlistService`. Because Part I invested in `PromotionStrategy`, `NotificationAdapter`, `EventRepository`, and `factory.py`, clean boundaries shrank both the human change surface and the agent blast radius.

---

## A.4 Real Failure Modes and What Caught Them

A book that shows only green checkmarks teaches the wrong lesson. Every catch below happened in this repository during `ch08`–`ch09` and changed either the code, the deployment config, or our workspace rules in `AGENTS.md`.

### 1. Pass-1 static checks: `ruff` (6 issues) and `mypy` (1 error)

The agent's first pass passed all `89` collected `pytest` tests immediately, yet failed both static gates:

- **`ruff check .` — 6 issues:** one `SIM102` (collapsible nested `if` inside `_is_disallowed_ip()`), four `E501` line-length violations exceeding the 100-character limit set in `pyproject.toml`, and one `I001` import ordering violation.
- **`mypy src tests` — 1 error:** an unused `# type: ignore[attr-defined]` comment under `strict = true`.

Both gates cleared cleanly on pass 2 (`All checks passed!`, `Success: no issues found in 25 source files`). That is exactly what cheap, deterministic harnesses are for: automated tools reject style drift and redundant suppressions in under a second so human reviewers never waste attention on them.

### 2. Security review catch: redirect-based SSRF bypass (NFR-5)

This was the single most important catch in the entire project.

During code review of `src/waitlist_app/adapters/webhook.py`, the agent's implementation looked textbook: `validate_webhook_url()` rejected non-HTTPS schemes, missing hostnames, embedded credentials (`user:pass@`), `localhost`, `.localhost`, private/loopback/link-local/multicast/reserved/unspecified literal IPs, IPv4-mapped IPv6 addresses (`::ffff:127.0.0.1`), and DNS resolutions pointing to non-public addresses. It even re-validated the URL immediately inside `send()` before opening the socket.

Every offline unit test passed — because tests injected a fake `transport` callable that never executed `urllib.request.urlopen()`.

In production, `_default_transport()` used `urllib.request.urlopen()`, whose default opener **automatically follows HTTP `301`, `302`, `303`, `307`, and `308` redirects**. An attacker controlling a legitimately public HTTPS webhook endpoint could answer the initial POST with:

```http
HTTP/1.1 302 Found
Location: http://169.254.169.254/latest/meta-data/
```

The initial URL would sail past `validate_webhook_url()`, and `urllib` would silently issue a second request straight to the cloud metadata endpoint — turning an allowed outbound webhook into a redirect-based SSRF bypass.

**The fix** (18 lines in `webhook.py`, 15 lines in `test_vip_and_webhooks.py`) replaced `urllib.request.urlopen()` with a module-level opener that refuses all redirects, returning the `3xx` status directly so the adapter logs it as a non-2xx failure:

```python
class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Disable automatic HTTP redirects to prevent redirect-based SSRF bypasses (NFR-5)."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: object,
        code: int,
        msg: str,
        headers: object,
        newurl: str,
    ) -> urllib.request.Request | None:
        return None


_NO_REDIRECT_OPENER = urllib.request.build_opener(_NoRedirectHandler())
```

And the regression test checks the handler directly instead of hiding behind a fake transport:

```python
def test_no_redirect_handler_blocks_ssrf_redirects() -> None:
    from waitlist_app.adapters.webhook import _NoRedirectHandler

    handler = _NoRedirectHandler()
    req = urllib.request.Request("https://hooks.example.com/in", method="POST")
    result = handler.redirect_request(
        req, None, 302, "Found", {}, "http://169.254.169.254/latest/meta-data/"
    )
    assert result is None
```

Fixing the bug even triggered a secondary `mypy` catch: removing an unnecessary `# type: ignore[override]` and typing the return as `urllib.request.Request | None` instead of bare `None` (`func-returns-value`). We recorded the root lesson in `AGENTS.md`: **offline fake-transport tests hide unsafe HTTP client defaults.** *(Residual risk noted in ADR-0003: re-validation narrows but does not eliminate DNS rebinding TOCTOU windows, and synchronous `urllib` delivery adds up to `timeout` seconds per request; hardened multi-tenant systems should pin resolved IPs or use an egress proxy plus a durable outbox/queue.)*

### 3. Prose arithmetic slip in agent summary

When the subagent finished `feat/vip-priority-webhooks`, its prose completion message claimed it had added **"52 new test cases"**. Running `pytest` directly told a different story:

- Baseline at `ch08` / `f7c9ff1`: **`43` collected**
- After agent pass: **`89` collected** (`+46`, not `+52`)
- After human redirect test: **`90` collected** (`+47`)

Why does this matter? Because six missing tests sound harmless on a 46-test PR, yet the exact same habit — trusting a model's self-reported summary — hides skipped test files, silently deleted assertions, or unrun checks on larger migrations. Never copy an agent's counts into a PR description, changelog, or status report without re-reading the runner output.

### 4. Real Vercel monorepo deployment catches

Shipping `examples/waitlist-app/` to Vercel (`sdlc-waitlist-app`) exposed four monorepo traps absent from local `uvicorn` testing:

1. **No root `[tool.vercel] entrypoint`.** Because `uv.lock` sits inside `examples/waitlist-app/` and hyphenated folder names are invalid Python module paths, adding a root `pyproject.toml` pointing at `examples.waitlist-app...` fails. Set **`Root Directory = examples/waitlist-app`** in Vercel instead.
2. **Catch-all `rewrites` broke routing (`07799cf`).** The `ch08` `vercel.json` had a catch-all rewrite (`"/(.*)"` → `"/api/index"`), which rewrote paths to `/api/index` and returned `404`. Removing `rewrites` left a three-line `$schema`-only file and restored native FastAPI routing.
3. **Python pin and `src/` bootstrap (`e3f654e`).** Vercel required `examples/waitlist-app/.python-version` (`3.12`) and an explicit `sys.path` insert for `../src` in `examples/waitlist-app/api/index.py`.
4. **CLI deploy target.** Do not run `vercel deploy --cwd examples/waitlist-app` while `rootDirectory` is `examples/waitlist-app`; push to `main` or run `vercel redeploy`.

---

## A.5 Reproducing the Suite Locally

You need **Python 3.12+** and **`uv`** installed locally. All commands below run in seconds without Docker, Postgres, or internet access once dependencies are synced.

### Run the backend verification gates

```bash
cd examples/waitlist-app
uv sync --all-groups

uv run ruff check .
uv run mypy src tests
uv run pytest -v
```

Expected verified output at `main` (from the repository state documented in this appendix):

- `ruff check .` → `All checks passed!`
- `mypy src tests` → `Success: no issues found in 25 source files` *(plus a benign note about unused override sections for `psycopg.*` and `tests.*` when the optional `postgres` extra is not installed)*
- `pytest -v` → `90 passed, 1 warning` *(a `StarletteDeprecationWarning` regarding `httpx` with `starlette.testclient`)*

Run the drift check from the repository root (or via `python ../../scripts/check_drift.py` inside `examples/waitlist-app/`):

```bash
python scripts/check_drift.py
```

Current verified output on `main`:

```text
Checked 8 state enum member(s), 9 protocol method(s), 10 AGENTS.md doc ref(s), 7 diagram mirror(s).
Drift check passed.
```

*(At the `ch09` merge commit, there were 5 diagram mirrors. Part III subsequently added `harness-loop.mmd` and `sdlc-five-loops.mmd`, bringing the mirror check to 7.)*

### Run the API interactively

```bash
cd examples/waitlist-app
uv run uvicorn waitlist_app.api.app:app --reload
```

In a second terminal, verify the health endpoint and one authenticated lifecycle flow (using the local defaults `dev-organiser-key` and `dev-attendee-key`):

```bash
curl http://127.0.0.1:8000/health

# Create an event (organiser key required)
curl -X POST http://127.0.0.1:8000/events \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-organiser-key" \
  -d '{"title": "Architecture Workshop", "capacity": 1}'
```

### Verify and build the ebook itself

From the repository root:

```bash
python scripts/check_drift.py
python scripts/verify_book.py
python scripts/build_book.py --formats html,epub,pdf
```

`scripts/build_book.py` runs `verify_book.py`, renders `diagrams/*.mmd` to SVG/PDF inside `ebook/src/assets/diagrams/`, expands mdBook include anchors for Pandoc, and rewrites `.svg` references to `.pdf` for LaTeX output.

### Environment variable reference

| Variable | Default | Used By | Purpose |
|---|---|---|---|
| `STORAGE_BACKEND` | `memory` | `factory.py` | Selects `memory`, `sqlite`, or `postgres` |
| `SQLITE_PATH` | `waitlist.sqlite3` | `factory.py` | File path when `STORAGE_BACKEND=sqlite` |
| `DATABASE_URL` | *(unset)* | `factory.py`, `postgres_repo.py` | Postgres DSN when `STORAGE_BACKEND=postgres` |
| `ORGANISER_API_KEY` | `dev-organiser-key` | `api/app.py` | Required `X-API-Key` for creating, opening, and cancelling events |
| `ATTENDEE_API_KEY` | `dev-attendee-key` | `api/app.py` | Required `X-API-Key` for reading events, registering, and cancelling seats |
| `PROMOTION_STRATEGY` | `fifo` | `factory.py` | Selects `fifo` or `vip` waitlist promotion policy (UC-5) |
| `WEBHOOK_URL` | *(unset)* | `factory.py` | Enables outbound signed webhook observer when non-empty (UC-6) |
| `WEBHOOK_SECRET` | `""` | `factory.py`, `webhook.py` | HMAC-SHA256 signing secret for `X-Waitlist-Signature` (NFR-6) |
| `WEBHOOK_TIMEOUT_SECONDS` | `3.0` | `factory.py`, `webhook.py` | Outbound POST timeout in seconds; must be `> 0` (NFR-7) |

---

## A.6 Upgrading from `STORAGE_BACKEND=memory` to Managed Neon Postgres

In-memory storage works well for unit tests and local demos, and `SQLiteEventRepository` works well for single-process experiments. Neither survives serverless production. As ADR-0001 explains, Vercel Python serverless functions run on ephemeral filesystems across concurrent instances: an in-memory dictionary vanishes on every cold start, and a local SQLite file produces split-brain state across instances.

Because every persistence call flows through `EventRepository`, switching to managed Postgres requires **zero edits** to `domain/`, `services/`, or `api/`. `PostgresEventRepository` (`src/waitlist_app/adapters/postgres_repo.py`) already implements the full contract: lazy `import psycopg` inside `__init__`, parameterised `%s` SQL everywhere (NFR-4), `BIGSERIAL PRIMARY KEY` for deterministic `seq` ordering, `UNIQUE (event_id, idempotency_key)` against concurrent retries across serverless instances, and startup `CREATE TABLE IF NOT EXISTS` DDL for fast prototyping.

For live customer workloads, swap startup DDL for versioned migrations (e.g. Alembic), use a pooled connection URI, and run `test_repository_contract.py` against staging Postgres in CI.

> **Snapshot (2026-12): Vercel and Neon setup.**
> Platform labels and CLI flags evolve faster than architecture principles. As of December 2026, the verified setup for `examples/waitlist-app/` is:
>
> 1. **Vercel project:** Connect the monorepo with **`Root Directory = examples/waitlist-app`**, keeping `.python-version` (`3.12`), the `src/` `sys.path` bootstrap in `api/index.py`, and the `$schema`-only `vercel.json`.
> 2. **Neon Postgres:** Provision a database (directly in Neon or via Vercel Storage), copy the **pooled** TLS URI (`sslmode=require`), and save it as `DATABASE_URL`.
> 3. **Driver extra:** Include `psycopg[binary]>=3.2.0` (`uv sync --extra postgres` locally; ensure the deployment installs the `postgres` extra).
> 4. **Encrypted env vars:** Set `STORAGE_BACKEND=postgres`, `DATABASE_URL`, strong random `ORGANISER_API_KEY` and `ATTENDEE_API_KEY` values, and optional Step 2 settings (`PROMOTION_STRATEGY=vip`, `WEBHOOK_URL`, `WEBHOOK_SECRET`, `WEBHOOK_TIMEOUT_SECONDS=3.0`).
> 5. **Deploy and verify:** Push to `main` or run `vercel redeploy`. Probe `GET /health`, then run a create → open → register → cancel smoke test and confirm rows persist across a fresh deployment.

---

## Closing Thought

Treat `examples/waitlist-app/` as a living lab bench rather than museum glass. Check out `ch08`, write your own specification for a small feature — say, event capacity updates or attendee CSV export — tighten `AGENTS.md` with the invariants that matter, run an agent against it, and compare your `git diff --stat`, linter pass, security review catches, and test delta against PR #1.

The durable edge in agentic software engineering is not finding a cleverer prompt. It is building clean seams, honest telemetry, executable drift checks, and a human review habit that still catches `302 -> http://169.254.169.254/` when every green test says you are safe.
