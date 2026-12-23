# 8. Git, Delivery and Maintenance

A pull request left open for three weeks rarely fails loudly on merge. Usually it merges, slips a broken routing rewrite past a green local test run, and hits production after its author has moved on. Minutes later, `GET /events` returns `404` on the live URL while local `pytest` stays green. Nobody dares touch the wiring because no test pins down what the working endpoints actually return — so another patch gets bolted onto the side, making the next release slower and riskier still.

You already know basic Git commands. Reliable teams treat version control, automated delivery, and safe evolution as one continuous loop. Chapters 3–7 gave you specs, diagrams, architecture decisions, design patterns, and a local verification baseline. This chapter finishes Part I by turning those artefacts into a repeatable delivery system: short-lived branches and atomic pull requests, a fast CI/CD gate targeting Vercel serverless functions, and characterisation tests that make evolving live code safe.

---

## 8.1 Branch, Commit and Pull-Request Discipline

Version control underpins every quality gate in software engineering. Years ago, Git was introduced mainly as a code repository — a smarter way to save snapshots and stop emailing `final_v2_REALLY_FINAL.zip`. That era is over. Today, Git is the **operational glue** connecting branches, automated tests, AST drift checks, security scans, preview deployments, and CI/CD pipelines. You cannot review reliably, automate checks on every change, roll back, or measure delivery speed until every edit has a name, an isolated history, and an owner. Because Git stores content-addressed snapshots in a directed acyclic graph, branching and reverting are cheap. Your workflow should exploit that cheapness.

### 8.1.1 Trunk-Based Flow and Short-Lived Branches

Branching policy decides integration pain long before a CI server runs. **Trunk-based development** maintains one deployable mainline (`main`), integrating changes via branches lasting hours to a couple of days (or direct trunk commits in high-trust teams). Unfinished features stay hidden behind configuration or feature flags, separating *integration* from *release*. In DORA's research programme (*Accelerate* and the annual *State of DevOps* reports), trunk-based development consistently correlates with higher throughput and lower instability because divergence never builds up.

**GitHub Flow** suits most product teams: protect `main`, branch per task, open a pull request, pass review and CI, merge, and delete the branch. When branches live a day rather than three weeks, GitHub Flow captures trunk-based benefits with a clear review checkpoint.

By contrast, **Gitflow** — with long-lived `develop`, `release`, and `hotfix` branches — targets packaged software on multi-version release trains. Its author, Vincent Driessen, added a 2020 note advising teams delivering continuously to pick a simpler model. For a continuously deployed web API, Gitflow adds drag without preventing defects.

| Workflow | Topology | Best fit | Primary failure mode |
|---|---|---|---|
| **Trunk-based** | `main` + hours-to-day branches | Continuously deployed services with CI and flags | Shipping incomplete flows with no off-switch |
| **GitHub Flow** | Protected `main` + short branches | Small-to-medium web and API teams | Letting branches linger for weeks |
| **Gitflow** | `main`, `develop`, `feature/*`, `release/*`, `hotfix/*` | Scheduled, multi-version releases | Slow, high-conflict release merges |
| **Forking** | Contributor forks + upstream PRs | Open-source without shared write access | Stale forks drifting behind `main` |

Long-lived branches are deferred big-bang integration. Two branches diverging for a fortnight accumulate contradictory assumptions that collide at once during the merge, after context is gone. Keep branches short, sync daily with `main`, and split big features into small merges.

### 8.1.2 Atomic Commits and Safe History

A pull request is easiest to review and undo when every commit is **atomic**: one coherent change that leaves checks green on its own. Bundling a rename, a new endpoint, an import sort, and a behaviour fix destroys three properties:

- **Reviewability:** reviewers cannot separate intent from accidental churn.
- **Bisectability:** `git bisect` lands on a sprawling diff mixing four plausible causes.
- **Reversibility:** reverting a bad fix forces you to manually unpick bundled cleanups.

Stage deliberate hunks with `git add -p` when your working tree mixes concerns. Write imperative subject lines ("Drop catch-all rewrite so native FastAPI routing preserves paths") and add a short body whenever the *why* is non-obvious. **Conventional Commits** prefixes (`feat:`, `fix:`, `docs:`, `chore:`, `test:`, `refactor:`) make history scannable and separate behaviour edits from structural changes.

Treat pushed commits on shared branches as public record:

| Situation | Command | Why |
|---|---|---|
| Undo a pushed commit | `git revert <hash>` | Appends an inverse commit; keeps shared history intact |
| Tidy unpushed local commits | `git rebase -i main` / `--amend` | Rewrites only local snapshots nobody else has pulled |
| Recover a lost local commit | `git reflog` + `git branch recover <hash>` | Reads Git's local `HEAD` log before expiry |
| Abort a messy merge | `git merge --abort` | Restores pre-merge state with zero data loss |

Never force-push `main` or any branch teammates share; on a solo branch after a local rebase, use `git push --force-with-lease`. Commit `.gitignore` *before* staging project folders, and treat any pushed secret as compromised immediately: rotate the credential first, then purge history.

### 8.1.3 Focused Pull Requests, Merge Rules and Tags

A **pull request (PR)** turns "I edited code" into "the team accepted this change." Configure branch protection on `main` to reject direct pushes and require one approving review plus green CI checks.

Keep PRs small and single-purpose. Reviewers spot logic bugs inside a 120-line diff; inside a 1,800-line diff they skim and approve from fatigue. Every PR description should cover four items:

1. **What changed:** files, routes, or config touched.
2. **Why:** the requirement, defect, or outage driving the edit.
3. **How to verify:** commands run and preview checks performed.
4. **Risk and rollback:** schema, env-var, or contract impact, and whether reverting restores prior behaviour.

Follow the **Golden Rule of Rebasing**: rebase *unpushed* local commits onto `main` for clean history, then merge shared branches normally (or squash-merge). Remember Git only detects *textual* conflicts on overlapping lines — never *semantic* incompatibility across files. Renaming a `Protocol` method on one branch while a colleague calls the old name on another merges silently; only static checks and tests catch it.

When a textual conflict does occur, treat it as routine rather than alarming. Run `git config --global merge.conflictstyle zdiff3` once so conflict markers include the common **ancestor** alongside both edits — seeing what the line said before either branch changed it usually makes the right merge obvious. Edit out all marker lines carefully, avoid blindly clicking "Accept Both" in an IDE (concatenated edits often compile while duplicating logic), verify the resolved file runs clean under `ruff`, `mypy`, and `pytest`, and remember `git merge --abort` is always a safe reset button. The best conflict prevention mirrors good architecture: short-lived branches, daily integration, clear module ownership, and a shared auto-formatter so diffs carry logic changes rather than whitespace churn.

Mark key states with **annotated tags**. Libraries typically use Semantic Versioning (`vMAJOR.MINOR.PATCH`). Companion and migration repos also benefit from milestone tags: here, `ch03`–`ch09` freeze each chapter's exact `examples/waitlist-app/` snapshot so readers can inspect `git diff ch07..ch08`.

---

## 8.2 CI/CD Pipelines: From GitHub Actions to Vercel

Manual deployment is slow and irreproducible. Whenever someone forgets a linter, installs from a stale laptop cache, or pastes files into a cloud console, a different system reaches users. **Continuous integration (CI)** turns Chapter 7's local checks into mandatory gates on every push and PR; **continuous delivery and deployment (CD)** carry green artefacts to production with explicit recovery paths.

### 8.2.1 Pipeline Stages and Fast Feedback

Order CI stages by **increasing cost**, failing fast on cheap deterministic checks:

1. **Dependency resolution (`uv sync --all-groups`):** installs pinned versions from `uv.lock`, catching manifest drift immediately.
2. **Static checks (`ruff check .` and `mypy src tests`):** enforces lint rules, import hygiene, and strict types across source and tests.
3. **Automated tests (`pytest -v`):** runs unit, boundary, contract, API, and characterisation tests using in-memory and SQLite adapters — zero external DB required.
4. **Integrity and build checks:** validates non-code artefacts. Our parallel `book-check` job runs `scripts/check_drift.py` (diagram mirrors, include anchors, `AGENTS.md` invariants) and builds the HTML edition with rendered Mermaid diagrams.

Run independent jobs in parallel and keep merge-blocking CI under roughly ten minutes. As Martin Fowler's *Continuous Integration* guidance notes, slow pipelines break the feedback loop: developers stop waiting for green, batch bigger changes, and recreate large-merge risk. Cache dependencies (`enable-cache: true` in `setup-uv`) and keep slow end-to-end checks thin.

> **Pitfall — Flaky tests destroy trust in red.** An intermittent test failure trains teams to blindly click "Re-run failed jobs." Once ignoring red becomes habit, genuine regressions merge straight to `main`. Quarantine flaky tests immediately, strip out shared state or clock coupling, and fix or delete them promptly.

### 8.2.2 Progressive Exposure and Deployment Incidents

**Continuous delivery** ensures every green commit is *ready* to deploy at the press of a button; **continuous deployment** ships every green commit automatically. Continuous deployment forces tight discipline: unfinished work needs a kill switch, gates cannot be skipped, and diffs stay small enough to isolate and revert.

Two primary-source incidents show why both *automation* and *progressive exposure* are mandatory:

- **Knight Capital (1 August 2012):** Per the U.S. SEC enforcement order (Release No. 34-70694, 2013), an engineer manually copied new order-routing code onto eight servers and missed one. The un-updated server triggered a repurposed feature flag tied to dormant 2003 code ("Power Peg"), executing runaway orders costing over \$460 million in ~45 minutes. Rolling back the seven updated servers during triage pushed the broken behaviour onto all eight, and 97 pre-open alert emails lacked an owner. *Manual deploys drift; untested rollbacks can worsen an outage.*
- **CrowdStrike (19 July 2024):** Per CrowdStrike's root-cause analysis (August 2024), configuration update "Channel File 291" slipped past a defective validator and pushed globally to Windows kernel sensors at once, triggering boot loops on roughly 8.5 million hosts. *Config is code*, and automation without staged rollout (canaries or rings) ships latent defects worldwide at maximum speed.

For a small FastAPI API, scale those guardrails proportionally: deploy strictly from CI/CD (never manual uploads), inspect per-PR preview deployments before merge, review routing config like code, and test rollback before an incident hits. If you hide incomplete work behind **feature flags**, distinguish short-lived *release flags* (deleted once rollout finishes), long-lived *operational kill switches* (tested regularly), and time-boxed *experiment flags*, and never repurpose a retired flag name for new behaviour, because dormant code paths can still wake up.

### 8.2.3 Environments and Ephemeral Serverless Persistence

Ship one immutable artefact across environments and inject differences solely via environment variables — Twelve-Factor App Factor III (*Config*). Never commit API keys, database URLs, or staging secrets.

Deploying to Vercel exposes a hard architectural constraint: **ephemeral serverless filesystems**. Python functions scale across concurrent instances and recycle on cold starts, so writing production state to local SQLite quietly loses data and causes split-brain reads.

ADR 0001 (Chapter 4) and the `Repository` / `Adapter` / `Factory` seams (Chapter 6) isolate that constraint completely:

| Environment | `STORAGE_BACKEND` | Adapter | Role |
|---|---|---|---|
| **Local dev & unit tests** | `memory` (default) | `InMemoryEventRepository` | Zero-setup, millisecond tests |
| **SQL / contract CI** | `sqlite` | `SQLiteEventRepository` | Relational query and constraint checks |
| **Vercel preview / prod** | `postgres` | `PostgresEventRepository` (`DATABASE_URL`) | Managed Postgres (e.g. Neon) surviving cold starts |

The factory in `src/waitlist_app/factory.py` selects the adapter behind `EventRepository`. Domain logic, state transitions, and HTTP routes stay identical across laptop, CI, and serverless edge. Keep preview and production credentials strictly isolated in the platform's environment settings (`DATABASE_URL`, `ORGANISER_API_KEY`, `ATTENDEE_API_KEY`, `WEBHOOK_SECRET`), so a pull-request preview deployment can never mutate live attendee registrations or fire webhooks at real customer endpoints.

### 8.2.4 Health Checks, Rollbacks and Outcome Signals

Shipping a bundle does not prove it serves traffic. Pair every deployment with three operational basics:

1. **Health endpoint (`GET /health`):** Our service returns `{"status": "ok"}` without mutating state, letting smoke checks verify runtime import, dependency wiring, and HTTP routing. For DB-backed deployments, pair a fast *liveness* probe (`/health`) with a *readiness* check verifying database connectivity.
2. **Rollback versus roll-forward:** Promoting the previous immutable deployment (or merging `git revert` on `main`) restores service without writing unverified code. Reserve roll-forward for irreversible migrations or critical security fixes. Use **expand-and-contract** schema changes (add nullable columns, dual-write, migrate readers, drop old columns later) so code rollbacks remain safe.
3. **Minimal observability:** Emit structured logs with request IDs — never API keys, `DATABASE_URL`, or webhook secrets. Route symptom alerts (`5xx` spikes, timeout rates, failed smoke checks) to an owner rather than a shared inbox nobody watches.

Judge pipeline health with DORA's five outcome metrics, split into two paired groups so gaming one exposes the other:

- **Throughput:** deployment frequency, change lead time, and failed-deployment recovery time.
- **Instability:** change fail rate and deployment rework rate (added in 2024 to expose unplanned cleanup deploys).

When throughput improves without driving up instability, your delivery loop is genuinely healthier.

> **Snapshot (2026-12): Vercel FastAPI monorepo setup.** Five verified gotchas apply when deploying a FastAPI app from a monorepo subdirectory (`examples/waitlist-app/`):
>
> 1. **Set `Root Directory = examples/waitlist-app` in Vercel project settings.** Project `sdlc-waitlist-app` treats that folder as its root, matching where `uv.lock` and `pyproject.toml` live.
> 2. **Do not add a root `pyproject.toml` with `[tool.vercel] entrypoint = "examples.waitlist-app..."`.** `uv.lock` lives inside `examples/waitlist-app/` and the hyphenated folder name is not a valid Python module path.
> 3. **Keep `examples/waitlist-app/vercel.json` free of catch-all `rewrites` to `/api/index`.** Adding `"source": "/(.*)" → "destination": "/api/index"` caused Vercel's native FastAPI preset to overwrite request paths to `/api/index` and return `404` on every route. Commit `07799cf` removed the rewrite so native routing preserves paths verbatim.
> 4. **Keep `.python-version` (`3.12`) and the `src/` `sys.path` bootstrap in `api/index.py`.** Pinning `3.12` aligns runtime behaviour with CI, and inserting `src/` onto `sys.path` guarantees package resolution on cold starts (commit `e3f654e`).
> 5. **Deploy via Git push to `main` or `vercel redeploy`.** Do *not* run `vercel deploy --cwd examples/waitlist-app` while `Root Directory` is `examples/waitlist-app`, or path doubling breaks project resolution.

---

## 8.3 Maintenance, Safe Refactoring and Characterisation Tests

Shipping a pipeline starts the longest phase of software's life. Robert Glass (*IEEE Software*, 2001) cited a durable rule of thumb: roughly **60 percent** of lifetime system cost occurs *after* initial release. Engineering teams spend most days in four maintenance modes:

- **Corrective:** fixing production defects.
- **Adaptive:** adjusting to new runtimes, deprecated APIs, platform quirks, or regulations.
- **Perfective:** adding features and performance improvements users request.
- **Preventative:** refactoring and debt paydown so future changes stay affordable.

### 8.3.1 Legacy Code Means Untested Code

Age does not define legacy code. Michael Feathers (*Working Effectively with Legacy Code*, 2004) gives the sharper practitioner rule: **legacy code is code without tests** — code you fear changing because nothing pins its behaviour. A hurried endpoint shipped last week with no tests is legacy; a ten-year-old module guarded by fast contract tests is not.

Feathers identifies two ways to edit untested code:

1. **Edit and pray:** read, guess, edit, click around manually, deploy, and hope.
2. **Cover and modify:** locate your *change points*, build automated tests locking current behaviour, and *then* edit under that safety net.

Break the "cannot test without refactoring, cannot refactor without tests" deadlock with the **smallest enabling change** — inject a parameter, introduce a `Protocol` seam, or swap in an in-memory adapter — just enough to run tests before deeper edits.

### 8.3.2 Characterisation Tests: Locking Golden Behaviour

Specification tests (Chapter 7) assert what code *should* do. When maintaining inherited code (or preparing for a major refactor) docs are often stale or missing, so a **characterisation test** flips the oracle: *current running behaviour* sets the expected output.

Follow four steps:

1. Call the target function or endpoint with realistic and boundary inputs.
2. Write an intentionally wrong expectation and run `pytest`.
3. Read the *actual* status code, JSON keys, defaults, and side effects from the failure message.
4. Promote those observed values into the assertion so the suite locks today's contract.

If probing reveals a quirk or suspected bug, **resist fixing it in the same commit**. Pin the observed behaviour first, commit the test net, and fix the bug later in its own reviewed PR. External callers often rely on undocumented quirks; characterisation tests stop you from breaking them silently.

In practice, trace one endpoint end to end rather than guessing from source comments. On `POST /events/{event_id}/registrations`, an initial probe passing an intentionally wrong expected tier or missing key set fails with the live response dictionary from FastAPI's `TestClient`; promoting that output pins `"tier": "STANDARD"`, `"status": "CONFIRMED"`, the echoed `"idempotency_key"`, and the exact set of eight JSON keys. When inheriting unfamiliar modules, modern tooling can speed up *reading* the code and suggesting edge cases to probe, yet the running system itself remains the sole oracle. Always verify any summary or generated test expectation against actual execution output before trusting it.

### 8.3.3 Small-Step Refactoring Under Green Tests

With behaviour pinned, **refactoring** improves internal structure without altering observable outputs (Martin Fowler's *Catalog of Refactorings*). Move in tiny, obviously behaviour-preserving steps and run tests after every edit. If the bar goes red, the *last* step broke something — revert it and take a smaller step.

Aim refactoring at concrete **code smells** rather than perfection:

- **Magic literals:** replace bare values (`8`, `3.0`) with named constants or config.
- **Deep nesting:** flatten conditionals with **guard clauses** (early returns).
- **Real duplication:** extract helpers when blocks genuinely change for the *same* reason.
- **Long functions / argument lists:** apply **SOFA** — **S**hort, **O**ne thing, **F**ew arguments, single **A**bstraction level, and group coupled inputs into dataclasses or Pydantic models.
- **Tangled I/O:** push SQL, HTTP, and filesystem work behind `Protocol` ports so core logic stays pure.

Commit refactors (`refactor:`) separately from feature or bug-fix commits (`feat:`, `fix:`) so reviewers verify each and `git revert` stays surgical.

### 8.3.4 Technical Debt Triage and Strangler Fig

Ward Cunningham's **technical debt** metaphor (1992) frames shortcuts as loans that charge **interest** on every future change. Distinguish **deliberate debt** (a tracked shortcut, such as starting locally with `InMemoryEventRepository` while scheduling `PostgresEventRepository` before launch) from **inadvertent debt** (drag accumulated through shifting requirements or untested patches).

Pay down principal where you actually pay interest (**high-churn modules** touched every sprint) not dormant files nobody edits. Follow the **Boy Scout Rule** within scope: leave the lines you already touch slightly cleaner, and log bigger problems in the backlog rather than smuggling rewrites into unrelated PRs.

When a subsystem genuinely defies incremental repair, use Fowler's **strangler fig** pattern (2004) instead of a big-bang rewrite. Place a routing seam in front of the legacy module, rebuild one slice behind the same contract, shift traffic to verify it live, and delete the old path only once production holds steady.

---

## 8.4 Running-Example Milestone (`ch08`)

Tag `ch08` closes Part I for the Event Sign-up & Waitlist Service right before Part II introduces `AGENTS.md`, the Step 2 VIP/webhook spec, and agentic implementation (`ch09`):

- `9fb1ee1` (`chore(ch08): add Vercel entrypoint, routing config, and characterisation tests`) — added the serverless wrapper and v1 golden schema lock.
- `0248345` (`chore(ch08): sort imports for ruff and commit uv.lock`, tagged `ch08`) — closed lint and lockfile gates.
- `e3f654e` and `07799cf` — two atomic post-`ch08` production fixes (adding `.python-version` plus the `src/` `sys.path` bootstrap, and dropping the catch-all rewrite causing `404` responses).

Five concise files complete the delivery and safety baseline.

### 1. Serverless ASGI entrypoint (`examples/waitlist-app/api/index.py`)

```python
{{#include ../../examples/waitlist-app/api/index.py}}
```

The `sys.path` bootstrap guarantees the `src/`-layout package resolves on Vercel cold starts, and `create_app()` wires the environment-selected adapter from `factory.py`.

### 2. Minimal routing configuration (`examples/waitlist-app/vercel.json`)

```json
{{#include ../../examples/waitlist-app/vercel.json}}
```

Omitting catch-all `rewrites` lets Vercel's native FastAPI preset preserve full request paths (`/health`, `/events/{event_id}/registrations`).

### 3. Pinned runtime version (`examples/waitlist-app/.python-version`)

```text
{{#include ../../examples/waitlist-app/.python-version}}
```

One line keeps local `uv`, GitHub Actions, and Vercel builds aligned on Python `3.12`.

### 4. Golden-behaviour lock (`examples/waitlist-app/tests/test_characterisation.py`)

```python
{{#include ../../examples/waitlist-app/tests/test_characterisation.py}}
```

This test locks exact v1 JSON key sets, initial statuses (`DRAFT`, `STANDARD`, `CONFIRMED`), seat count (`0`), and echoed `idempotency_key` across event creation, opening, and registration. Never weaken these assertions to force a new feature green. In `ch09`, when VIP priority promotion and outbound webhooks arrive on top of this service, passing `test_characterisation.py` unmodified is what proves existing v1 callers remain unbroken, including verifying that default registrations still land as `STANDARD` and `CONFIRMED` when no `tier` field is supplied.

Notice also how commit `0248345` sorted imports to satisfy `ruff` and committed `uv.lock` right before tagging `ch08`. That small hygiene step ensured both CI jobs booted from pinned dependencies on a fresh runner rather than relying on a warm local environment.

### 5. Dual-job CI pipeline (`.github/workflows/ci.yml`)

```yaml
{{#include ../../.github/workflows/ci.yml}}
```

Two parallel jobs gate every push to `main` and every pull request: **`waitlist-app`** runs `uv sync --all-groups`, `ruff check .`, `mypy src tests`, and `pytest -v`; **`book-check`** runs `scripts/check_drift.py` and builds the HTML edition with rendered Mermaid diagrams.

| Tag | Milestone | Key artefacts |
|---|---|---|
| `ch03` | Requirements, MoSCoW, NFRs | `docs/specs/event-signup-waitlist.md` |
| `ch04` | Context/C4 views & ADRs | `context.mmd`, `c4-containers.mmd`, `docs/adr/0001–0002` |
| `ch05` | UML state, sequence & class models | `waitlist-state.mmd`, `signup-sequence.mmd`, `domain-class.mmd` |
| `ch06` | Patterns & FastAPI service | `ports/`, `adapters/`, `domain/strategies.py`, `factory.py`, `api/app.py` |
| `ch07` | Quality & AppSec baseline | Unit, state-machine, contract, API, and AppSec tests |
| **`ch08`** | **Git, CI/CD & characterisation lock** | **`api/index.py`, `vercel.json`, `.python-version`, `test_characterisation.py`, `ci.yml`** |

---

## 8.5 Try This

Spend 15–20 minutes applying these checks to an active repository:

> **Try this 1 — Protect `main` and split one messy branch.**
> Enable branch protection requiring one approving review and passing CI checks. On an unpushed branch mixing formatting, refactoring, and a fix, split the edits into atomic commits with `git add -p` or `git rebase -i`.

> **Try this 2 — Audit CI ordering and flaky tests.**
> Inspect your workflow YAML timings. Put lockfile sync and fast static checks (`ruff`, `mypy`) before integration tests, run independent jobs in parallel, and quarantine your flakiest test with a tracked issue.

> **Try this 3 — Rehearse your health check and rollback.**
> Verify your live service exposes a non-mutating health check (`GET /health`) and confirm your previous deployment can be re-promoted without a rebuild or broken schema change. Test that rollback once against preview or staging.

> **Try this 4 — Pin one unguarded boundary with a characterisation test.**
> Pick an endpoint you plan to refactor soon that lacks a strict schema test. Run an intentionally wrong assertion, capture the actual response keys and defaults, and commit `tests/test_characterisation.py` *before* editing production code.

---

> **Agent Bridge:** Every guardrail here powers autonomous work in **Chapter 9** and **Part III**. When a coding agent implements a feature on a short-lived branch, **atomic pull requests** keep human review fast and blast radius bounded; the exact **CI gates** in `.github/workflows/ci.yml` (`ruff`, `mypy`, `pytest`, `check_drift.py`) act as the non-negotiable completion oracle rejecting broken output automatically (Chapter 11); and **characterisation tests** in `tests/test_characterisation.py` lock v1 contracts so no agent can weaken or quietly alter existing behaviour while evolving legacy code (Chapter 12). Without Git discipline, automated pipelines, and golden-behaviour locks, agent speed only ships defects faster.

---

### Sources

- Chacon, S., & Straub, B. (2014). *Pro Git* (2nd ed.). Apress. [git-scm.com/book](https://git-scm.com/book/en/v2).
- *Conventional Commits 1.0.0*. [conventionalcommits.org](https://www.conventionalcommits.org/en/v1.0.0/).
- CrowdStrike (2024). *External Technical Root Cause Analysis — Channel File 291*. [crowdstrike.com](https://www.crowdstrike.com/wp-content/uploads/2024/08/Channel-File-291-Incident-Root-Cause-Analysis-08.06.2024.pdf).
- Cunningham, W. (1992). "The WyCash Portfolio Management System." *OOPSLA Experience Report*. [c2.com](http://c2.com/doc/oopsla92.html).
- DORA (2019–2024). *Accelerate State of DevOps Reports* and *DORA metrics*. [dora.dev/guides/dora-metrics](https://dora.dev/guides/dora-metrics/).
- Driessen, V. (2010; updated 2020). "A successful Git branching model." [nvie.com](https://nvie.com/posts/a-successful-git-branching-model/).
- Feathers, M. (2004). *Working Effectively with Legacy Code*. Prentice Hall.
- Forsgren, N., Humble, J., & Kim, G. (2018). *Accelerate*. IT Revolution Press.
- Fowler, M. (2004). "StranglerFigApplication." [martinfowler.com](https://martinfowler.com/bliki/StranglerFigApplication.html).
- Fowler, M. (2006; revised 2024). "Continuous Integration." [martinfowler.com](https://martinfowler.com/articles/continuousIntegration.html).
- Fowler, M. (2018). *Refactoring* (2nd ed.). Addison-Wesley. [refactoring.com/catalog](https://refactoring.com/catalog/).
- Glass, R. L. (2001). "Frequently Forgotten Fundamental Facts about Software Engineering." *IEEE Software* 18(3), 110–112.
- Preston-Werner, T. et al. *Semantic Versioning 2.0.0*. [semver.org](https://semver.org/).
- U.S. SEC (2013). *In the Matter of Knight Capital Americas LLC*, Release No. 34-70694. [sec.gov](https://www.sec.gov/litigation/admin/2013/34-70694.pdf).
- Wiggins, A. (2011). *The Twelve-Factor App — III. Config*. [12factor.net/config](https://12factor.net/config).
