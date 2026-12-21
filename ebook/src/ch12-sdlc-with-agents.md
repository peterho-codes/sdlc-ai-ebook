# 12. The SDLC, Phase by Phase, with Agents

Hand an autonomous coding agent to a team with vague tickets, stale architecture docs, patchy tests, and manual deploys, and you will not fix the dysfunction — you will amplify it. Pull requests arrive faster, reviewers fall behind, shallow tests mask silent regressions, and production incidents trace back to choices nobody remembers approving.

Google's **DORA** research — both its 2024 report and the **2025 *State of AI-Assisted Software Development* report** — documents this exact pattern. AI acts as an **amplifier**, not a corrective: strong teams with fast feedback loops and decoupled architecture gain leverage; struggling teams accelerate existing bottlenecks. DORA's 2025 data shows a sharp split: AI adoption correlates **positively with delivery throughput**, yet keeps a **negative relationship with delivery stability** wherever automated tests, small batches, and loosely coupled architecture are missing.

Textbooks often respond by listing eight linear phases — planning, requirements, analysis, design, implementation, testing, deployment, maintenance — and bolting "use AI here" onto each line. That misses how agentic work behaves. When an agent drafts an adapter in three minutes, those boundaries compress into interlocking loops connected by repository artefacts. Drawing conceptually on Osmani, Saboo, and Kartakis, *The New SDLC with Vibe Coding* (Google, May 2026) — shifting from linear hand-offs and unguided prompting towards disciplined human–agent loops — this chapter maps day-to-day delivery onto **five operational loops**, each reusing the Part I artefacts directly.

![Five Operational Agentic SDLC Loops](assets/diagrams/sdlc-five-loops.svg)

| Operational loop | Part I foundation | Primary repository artefacts | Human focus in the loop |
|---|---|---|---|
| **Loop 1:** Requirements & Specification | Ch 3 (use cases, MoSCoW, NFRs) | `docs/specs/<feature>.md` | Clarify intent, trade-offs, abuse cases, and acceptance criteria |
| **Loop 2:** Design & Architecture | Ch 4–6 (C4, UML `.mmd`, ADRs, patterns) | `docs/adr/`, `docs/diagrams/*.mmd`, `AGENTS.md` | Guard seams, fight clone sprawl, keep boundaries explicit |
| **Loop 3:** Implementation & Code Review | Ch 6–8 (patterns, PR flow) | `src/`, `tests/`, `git worktree` branches | Choose Conductor vs. Orchestrator; hunt the final 20% |
| **Loop 4:** Verification & Security | Ch 7 (tests, static checks, AppSec) | `tests/`, `ruff`, `mypy`, SAST, eval checks | Probe real defaults, enforce layered defences, stop false confidence |
| **Loop 5:** Delivery & Legacy Evolution | Ch 8 (CI/CD, deployment, refactoring) | `.github/workflows/`, `vercel.json`, `tests/test_characterisation.py` | Maintain release gates, verify production wiring, lock legacy behaviour |

Notice the dotted edge running from Loop 5 back to Loop 1: production telemetry, review catches, and deployment surprises feed updated specs, ADRs, drift checks, and characterisation tests for the next cycle.

---

## 12.1 Loop 1: Requirements & Specification (Revisits Ch 3)

In Chapter 3, requirements usually failed by being too sparse (a one-line ticket saying *"Add VIP waitlist and webhooks"*) or too bloated (a 40-page document stale before sprint two). With agents, sparse tickets fail faster. A human receiving a vague ticket interrupts a colleague within twenty minutes to clarify VIP ordering or `500` handling. An agent rarely stops to ask; it fills the gap with the statistical average of its training corpus and writes 600 lines around that guess.

The fix is **turning the agent into an adversarial interviewer** before authorising production code.

### Running an adversarial spec interview

Start with a brief human statement (goal, primary actor, outcome) plus links to `AGENTS.md`, `docs/diagrams/waitlist-state.mmd`, and relevant ADRs. Give the agent a *read-only* prompt: do not plan files or edit code yet — interrogate the request until ambiguities, races, and non-functional requirements (NFRs) surface.

Push the interview across five defect classes that one-line tickets almost always omit:

1. **Lifecycle and boundary edge cases.** Against `waitlist-state.mmd`, what happens when a VIP registers on a `DRAFT` or `CANCELLED` event, cancels after being `PROMOTED`, or upgrades from `STANDARD` — keep original timestamp or rejoin the queue?
2. **Concurrency and ordering races.** If two callers claim the last seat simultaneously, or a cancellation collides with promotion, which transaction wins? Does notification dispatch fire *before* or *after* state persistence commits?
3. **Idempotency and replay semantics.** If a client retries a timed-out `POST /registrations` with the same `Idempotency-Key`, should the webhook fire once or twice? What if the same key returns with a different email payload?
4. **Failure containment.** When a downstream webhook hangs or returns HTTP `503`, must the booking roll back, retry synchronously, or succeed with bounded warning logs? On serverless functions, synchronous retries eat request-duration budget.
5. **Security and authorisation NFRs.** Who may configure webhook URLs? What blocks `http://127.0.0.1`, IPv4-mapped IPv6 (`::ffff:127.0.0.1`), or metadata IPs (`169.254.169.254`)? How are payloads signed, and what must stay out of warning logs?

In our running example's `docs/specs/vip-priority-and-webhooks.md`, those exact checks produced `UC-5` (VIP promotion), `UC-6` (outbound webhooks), and four testable NFRs: `NFR-5` (SSRF validation), `NFR-6` (HMAC-SHA256 signing), `NFR-7` (bounded timeout, fail-open delivery), and `NFR-8` (no secret values in logs or errors).

A reusable read-only prompt gets the interview moving cleanly:

> *"Read `AGENTS.md`, `docs/diagrams/waitlist-state.mmd`, and the draft goal below. Do not propose code or edit files yet. Ask up to ten sharp questions exposing missing lifecycle edge cases, concurrency races, idempotency conflicts, downstream failure semantics, and security or authorisation NFRs. Flag every assumption a coding agent would otherwise guess silently, and suggest what belongs in `Won't` for v1."*

### From vague ticket to executable specification

Compare the two starting points side by side:

| Dimension | One-line ticket dumped into generation | Adversarial spec interview (`docs/specs/*.md`) |
|---|---|---|
| **Unstated assumptions** | Filled silently with training-data averages | Surfaced as explicit questions and answered by humans |
| **Scope control** | Agent invents bonus features (queues, retries, admin UI) | MoSCoW (`Must` / `Should` / `Won't`) caps the slice |
| **Concurrency & state** | Ad-hoc `if` checks scattered in routes or services | Anchored to `waitlist-state.mmd` and `signup-sequence.mmd` |
| **Security NFRs** | Added inconsistently or omitted altogether | Numbered invariants (`NFR-5`–`NFR-8`) wired straight to tests |
| **Acceptance oracle** | "Looks reasonable when I click around" | Concrete pass/fail conditions mapped to `pytest` assertions |

When analysts and tech leads collaborate in Loop 1, the role split becomes sharper, not blurrier. The **analyst** owns domain semantics, stakeholder trade-offs, and MoSCoW cuts ("do we actually need configurable retry backoff in v1, or is fail-open logging enough?"). The **tech lead** owns architectural fit, concurrency invariants, and NFR thresholds ("no new runtime dependencies; `3.0 s` default timeout; stdlib only"). The **agent** acts as a tireless devil's advocate that reads the draft alongside existing code and asks, *"You wrote that duplicate emails are rejected, yet UC-2 permits idempotent replay — which check runs first?"*

### Knowing when to stop specifying

Avoid the opposite trap, **waterfall-by-markdown**, by scaling specification effort to blast radius:

- **Low blast radius** (copy change, isolated bug fix): five-line issue plus a failing reproduction test.
- **Medium blast radius** (feature inside an existing seam, like Step 2): one- to two-page `docs/specs/<feature>.md` with MoSCoW, edge cases, and numbered NFRs.
- **High blast radius** (new external integration, schema migration, auth boundary): full interview, new ADR (Loop 2), threat notes, and explicit human sign-off.

Exit check: *could two engineers reading this spec independently write tests against the same observable contract?* If not, ambiguity is still hiding in prose.

---

## 12.2 Loop 2: Design & Architecture (Revisits Ch 4–6)

Loop 2 decides *where* the change lives and *which boundaries may not move*. The context views, C4 diagrams, Mermaid UML models, ADRs, and Python `Protocol` seams from Part I (Chapters 4–6) stop being post-hoc docs and become structural guardrails written *before* generation.

### ADR-first boundaries

Agents optimise for local task completion. Without stated boundaries, the shortest path to green webhook tests is importing `httpx` or `requests`, signing payloads inside a FastAPI route, and keeping configuration in globals. Every shortcut passes locally and erodes architecture globally.

Write or confirm a short ADR (`docs/adr/NNNN-<slug>.md`, under 40 lines) *before* coding starts, answering four questions:

1. **Which seam absorbs the change?** In `ADR 0003`, webhooks live behind `NotificationAdapter` in `src/waitlist_app/adapters/webhook.py`, wired in `src/waitlist_app/factory.py` — leaving `WaitlistService` and routes untouched.
2. **What dependency constraints apply?** Python 3.12 stdlib only — zero new entries in `pyproject.toml` — keeping Vercel cold starts lean and supply-chain surface flat.
3. **How is the boundary testable offline?** An injectable `transport: WebhookTransport | None` callable keeps unit tests deterministic without internet calls.
4. **Which residual risks are accepted?** Documenting DNS rebinding (TOCTOU) and synchronous timeout latency stops future agents from "helpfully" adding speculative queues during unrelated fixes.

### Keeping Mermaid C4 and UML diagrams alive alongside code

In traditional teams, architecture diagrams sit inside Miro or Confluence, drifting quietly out of sync within two sprints. Agents cannot inspect binary whiteboards reliably, and humans stop trusting stale pictures. Keep your diagrams as plain-text Mermaid `.mmd` files in version control — single-source under `diagrams/` and mirrored byte-for-byte into `examples/waitlist-app/docs/diagrams/` — and treat updates to them as **part of the same PR** as code changes.

Three views directly govern agent edits: `c4-containers.mmd` (which box owns the adapter and outbound edges), `domain-class.mmd` (exact `Protocol` signatures and concrete classes), and `waitlist-state.mmd` / `signup-sequence.mmd` (legal transitions and side-effect ordering). When a change adds no new box, state, or port method, leave the diagrams untouched — proof the change stayed inside an existing seam.

### Fighting structural clone sprawl

A quieter architectural threat than boundary violations is **structural clone sprawl**. Generating a fresh 25-line helper is cheaper for an agent than searching the repository, checking whether an existing helper generalises cleanly, and updating callers.

**GitClear's 2025 *AI Copilot Code Quality Report*** — analysing **211 million changed lines (2020–2024)** — shows the crossover plainly: **within-commit copy/paste lines overtook refactored ("moved") lines for the first time.** "Moved" code fell from roughly **24–25%** down to **9.5%** by 2024, while copy-pasted lines rose from **8.3%** to **12.3%**, driving surging code clones and a **cumulative refactor deficit**. Near-identical validators and duplicated branches accumulate quietly; when a security bug hits one copy, its twin stays vulnerable.

Counter clone sprawl with three mechanical habits:

1. **Name reusable helpers up front.** List canonical utilities in `AGENTS.md` and task prompts ("reuse `validate_webhook_url` and `_is_disallowed_ip`; do not re-implement IP parsing"). On review, check `git diff` for newly defined helpers duplicating existing validators, URL parsers, date formatters, or error mappers before merging.
2. **Run periodic, feature-free refactor passes.** Consolidate duplicates in dedicated PRs that *move* code without mixing in feature changes, proving behaviour stays identical against untouched tests. A tight scope prompt — *"extract shared IP validation into one helper, change zero public signatures, keep `tests/test_characterisation.py` untouched"* — reverses the copy/paste trend safely.
3. **Keep `check_drift.py` green in CI.** Our stdlib `ast` script checks every `EventStatus` and `RegistrationStatus` member against `waitlist-state.mmd`, every public `EventRepository` and `PromotionStrategy` method against `domain-class.mmd`, all `AGENTS.md` `docs/...` paths, and byte-for-byte diagram mirrors — failing merges on silent drift in under a second.

| Architectural change | Update ADR? | Update `.mmd`? | Follow-up action |
|---|---|---|---|
| New external dependency, network egress, or trust boundary | **Yes** — new `Accepted` ADR | **Yes** — `c4-containers.mmd` | Re-check `AGENTS.md` invariants & egress controls |
| New concrete strategy/adapter behind existing `Protocol` | Only if introducing new NFRs/trade-offs (`ADR 0003`) | **Yes** — `domain-class.mmd` | Run `check_drift.py`; verify guarded core untouched |
| Repeated helper logic spotted across 2+ PRs | No | Only if extracting a new core seam | Open a separate feature-free refactor PR |
| Internal bug fix preserving all ports & states | No | No | Add regression test proving the fixed edge case |

By the end of Loop 2, an agent stepping into Loop 3 should have almost no room to invent surprise architecture. The boundaries are written, the seams are named, and the drift check stands ready to reject silent deviations.

---

## 12.3 Loop 3: Implementation & Code Review (Revisits Ch 6–8)

Implementation used to be the slowest part of the SDLC and code review a modest tax paid at the end. Agentic tooling inverts that ratio. Writing a first working pass drops from days to minutes; **deciding how to direct the work and reviewing what comes back becomes the primary engineering bottleneck.**

### Conductor vs. Orchestrator: choosing the right execution mode

Not every task deserves autonomous parallel execution. In day-to-day Loop 3 work, developers switch cleanly between two distinct modes: **Conductor** and **Orchestrator**.

In **Conductor mode**, you pair interactively with a single agent in one working tree. You watch its reasoning, interrupt early when it heads down the wrong seam, inspect diffs hunk by hunk, and steer design trade-offs turn by turn. Conductor mode shines when the problem is ambiguous, the debugging trail is genuinely unfamiliar, or a small architectural choice carries wide downstream consequences — chasing a subtle race condition, negotiating a tricky database migration, or spiking a new serverless adapter.

In **Orchestrator mode**, you step back from line-by-line steering and act more like a tech lead delegating crisp work packages. Once Loop 1 and Loop 2 have locked down independent specs, ADRs, and contracts, you dispatch multiple agent sessions concurrently — each isolated in its own **`git worktree`** or branch so edits, test runs, and caches never collide. Your job shifts from guiding keystrokes to preparing airtight task briefs, monitoring exit gates (`ruff`, `mypy`, `pytest`, `check_drift.py`), reviewing atomic PRs, and resolving merge conflicts at the boundary.

| Dimension | Conductor mode | Orchestrator mode |
|---|---|---|
| **Session shape** | Interactive single-agent pairing in one checkout | Parallel delegated runs across isolated `git worktree` checkouts |
| **Best suited for** | Ambiguous design, tricky bugs, legacy exploration, spikes | Independent, well-specified features, tests, docs, or small refactors |
| **Pre-work required** | Light — rough problem statement + fast steering | High — airtight spec, ADR, seam invariants, and automated checks |
| **Human attention** | Continuous, turn-by-turn feedback | Front-loaded in brief; back-loaded in strict PR review |
| **Primary risk** | Getting sucked into micromanaging trivial boilerplate | Rubber-stamping large parallel diffs or hidden merge conflicts |

A simple rule keeps teams out of trouble: **default to Conductor when you could not yet grade the solution automatically; graduate to Orchestrator only when the task has clear boundaries, zero shared mutable files, and objective pass/fail checks.**

> **Snapshot (2026-12): Multi-agent IDE and CLI orchestration workflows.** Current coding-agent environments (such as agent-native IDEs, terminal harnesses, and cloud task runners) typically wrap Orchestrator mode around three primitives: (1) lightweight `git worktree add ../wt-feature-a -b feat/a` isolation so parallel runs never trample `.venv`, untracked build outputs, or each other's working trees; (2) per-task permission sandboxes restricting shell commands, network egress, and protected paths (for example, denying edits to `tests/test_characterisation.py`); and (3) structured subagent or PR hand-off queues that surface diff summaries alongside exact CI check logs. Because vendor CLI flags, IDE panel layouts, and worktree automation commands evolve every quarter, keep your team's orchestration scripts thin, repository-local, and driven by the same standard `pytest`/`ruff`/`mypy` entrypoints that humans run.

### The 80% problem

Experienced engineers notice a consistent curve when adopting agents in Loop 3 — often called **the 80% problem**. Coding agents race through the **first 80%** of a feature at startling speed: data classes, Pydantic schemas, CRUD endpoints, strategy registration, docstrings, happy-path tests, and mirrored Mermaid edits. In our Step 2 build (`feat/vip-priority-webhooks`), an isolated coding agent working strictly from `AGENTS.md`, the spec, `ADR 0003`, and the `.mmd` diagrams completed **six modified tracked files (`+131 / -11` lines)** plus **two brand-new files** (`adapters/webhook.py` and `tests/test_vip_and_webhooks.py`) in **3 minutes and 21 seconds** of wall time — leaving `WaitlistService`, `tests/test_characterisation.py`, and `pyproject.toml` completely untouched.

That speed creates a seductive illusion that the feature is "basically done". In reality, **the final 20% dominates total engineering effort, risk, and senior judgement**:

- Subtle edge cases between requirements (mixed public/private DNS answers, naive vs. timezone-aware `datetime` serialisation).
- Unsafe library and runtime defaults hidden beneath convenient abstractions or mocked unit tests.
- Integration quirks across real HTTP transports, databases, and serverless runtimes (cold starts, path rewriting, Python minor-version mismatches).
- Security hardening, secret-leak hygiene, and failure containment under load.
- Deployment wiring, environment variables, rollback paths, and operational observability.

Teams that budget 80% of their time for generation and 20% for verification consistently get bitten by the inverse reality. Treat the fast first draft as **scaffolding that buys you more time to inspect the hard 20%**, never as permission to skip engineering scrutiny.

### Five AI-specific code review failure modes

Reviewing an agent-authored pull request is *not* the same cognitive task as reviewing a colleague's pull request. Human teammates get tired, miss typos, and occasionally over-engineer — yet their mistakes usually correlate with parts of the code they found confusing. Language models produce smooth, idiomatic, confident prose and code uniformly across easy and subtle lines alike. Watch specifically for five AI-specific failure modes:

1. **Plausible-looking subtle bugs.** Agent code reads effortlessly: clear names, crisp type annotations, neat helper decomposition. That polish lowers reviewer vigilance precisely where logic slips occur — an inverted boundary comparison (`>` instead of `>=`), an exception caught one layer too broad, a timestamp stripped of timezone info, or a lock released before a notification commits. Read invariants and state transitions, not stylistic fluency.
2. **Hallucinated or misremembered API flags and annotations.** Models blend versions of fast-moving frameworks, inventing nonexistent CLI flags, passing deprecated keyword arguments, or sprinkling defensive suppressions that mask real errors. During pass 1 of our Step 2 run, `mypy` caught an unused `# type: ignore[attr-defined]`; later, during the redirect-handler fix, `mypy` flagged an unnecessary `# type: ignore[override]` alongside a `func-returns-value` mismatch caused by returning bare `None` instead of `urllib.request.Request | None`. Never assume an agent's comment explaining *why* a suppression or flag is needed is factually accurate.
3. **Unsafe client defaults masked by offline fakes.** This is the single sharpest catch from our Step 2 telemetry log. The agent implemented `validate_webhook_url()` carefully — blocking `localhost`, `*.localhost`, literal private/loopback/link-local/multicast/reserved/unspecified IPs, **IPv4-mapped IPv6 addresses** (`::ffff:127.0.0.1`), and mixed DNS responses — and wrote clean tests proving those checks rejected bad URLs. Yet `_default_transport()` called **`urllib.request.urlopen()` directly**. By default, Python's `urllib` automatically follows HTTP `301`, `302`, `303`, `307`, and `308` redirects. An attacker controlling a legitimate public HTTPS webhook URL could pass every check in `validate_webhook_url()` cleanly and then return `302 Found` pointing at `http://169.254.169.254/latest/meta-data/`, bypassing the entire SSRF boundary on the second hop.

   Because unit tests injected a fake `transport` callable and monkeypatched `urlopen`, the entire 89-test suite stayed green. Human security review caught the default behaviour, replaced bare `urlopen()` with an explicit `_NoRedirectHandler` opener, and added `test_no_redirect_handler_blocks_ssrf_redirects()` to lock the fix:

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

4. **Unverified self-reported PR metrics.** Language models summarise work with confident precision even when their arithmetic is wrong. In Step 2, the coding agent's final report claimed it had added **"+52 new test cases"**. Checking `pytest` directly showed **89 passed** against the **43-test baseline** — an actual delta of **+46 tests** (rising to **90 passed** after the human review redirect test was added). Whether the agent double-counted parametrised cases or edited lines does not matter; the operational lesson is absolute: **never copy an agent's self-reported counts, coverage figures, line totals, or "all checks passed" prose into a PR approval or release note without verifying directly against tool output.**
5. **Reviewer overload and rubber-stamping.** When one engineer can generate four pull requests before lunch, human review capacity saturates quickly. Faced with 1,200-line diffs wrapped in green check marks and neat bulleted summaries, reviewers unconsciously downgrade from *verifying correctness* to *glancing for obvious syntax ugliness*. Combat overload structurally: enforce small atomic PRs, review tests and guarded-file diffs *before* implementation code, and treat any PR exceeding ~400 net non-test lines as a candidate to split rather than skim.

### An AI-PR Review Checklist (distinct from a human PR checklist)

A standard human PR checklist asks whether the code matches team style, solves the ticket, has tests, and handles errors. For agent-authored PRs, keep those baseline checks in CI and focus human attention on the risks specific to probabilistic code generation:

- [ ] **Tool-verified claims:** Compare every number in the PR summary (test count delta, files changed, lint/type status, benchmark figures) directly against CI output — never trust the agent's prose summary.
- [ ] **Guarded files & seams intact:** Confirm `git diff --stat` shows zero unintended edits to protected paths (`WaitlistService`, `tests/test_characterisation.py`, `pyproject.toml`, workflow files, or spec files loosened to make a failing test pass).
- [ ] **Client & library defaults inspected:** Check real defaults on HTTP clients, SQL drivers, parsers, crypto, and subprocesses (redirects, TLS, timeouts, escaping, deserialisation) rather than trusting mocked tests.
- [ ] **Mock blind spots exposed:** Ask which production code paths were monkeypatched away during testing. Ensure security boundaries and error handlers are exercised directly against real framework or stdlib primitives.
- [ ] **Suppression & flag audit:** Inspect every added `# type: ignore`, `# noqa`, `skip`, `xfail`, fallback `except Exception`, and unfamiliar SDK option for validity and justification.
- [ ] **Clone sprawl vs. reuse:** Scan new helpers for duplicated validation, formatting, or error-handling blocks that already exist elsewhere in the repository.
- [ ] **NFR & abuse-case traceability:** Map each numbered NFR (`NFR-5`–`NFR-8`) to concrete assertions that would *fail* if the guard were deleted.
- [ ] **Artefact & drift sync:** Verify ADRs, single-source `.mmd` diagrams, and mirrors updated cleanly (`check_drift.py` green), with no speculative out-of-scope features snuck in.
- [ ] **Human comprehension check:** Before clicking Approve, verify you can explain *why* each non-trivial branch exists and how it fails under load or bad input. If you cannot explain it, you cannot maintain it on call.

---

## 12.4 Loop 4: Verification & Security (Revisits Ch 7)

If Loop 3 is where speed feels exhilarating, Loop 4 is where engineering discipline earns its keep. Remember the hard empirical lesson that underpins the entire second half of this book: faster code generation does not automatically produce safer or more reliable software. In fact, left unverified, it systematically shifts risk downstream.

### What primary empirical research actually tells us

Three independent lines of primary evidence establish why Loop 4 cannot be reduced to "ask the agent to write some unit tests":

1. **Raw model output is frequently vulnerable.** In **Pearce, Ahmad, Tan, Dolan-Gavitt, and Karri (IEEE S&P, 2022)**, *"Asleep at the Keyboard? Assessing the Security of GitHub Copilot's Code Contributions"*, researchers evaluated GitHub Copilot across **89 CWE-relevant scenarios**, generating **1,689 programs**, and found that approximately **40%** contained security vulnerabilities. Newer models have improved on textbook snippets since 2022, yet the structural cause remains unchanged: models predict code shaped like public training corpora, where insecure defaults, incomplete boundary checks, and naive API usage appear constantly.
2. **Developers become *more confident* while writing *less secure* code.** The most sobering finding comes from human-subjects research. **Perry, Srivastava, Kumar, and Boneh (ACM CCS, 2023)**, *"Do Users Write More Insecure Code with AI Assistants?"*, ran a controlled user study across security-sensitive programming tasks and found two coupled effects: participants using an AI assistant wrote **significantly less secure code** than unassisted controls, *and simultaneously* expressed **significantly higher confidence** that their solutions were secure. Crucially, participants who exercised greater scepticism — trusting the AI less and interrogating or iterating on prompts carefully — produced fewer vulnerabilities. Overconfidence, not ignorance alone, is what turns an AI mistake into a production breach.
3. **Speed without safeguards creates a stability penalty.** Stepping up from individual snippets to team delivery metrics, **Google DORA (2024; 2025 *State of AI-Assisted Software Development*)** shows the exact organisational echo of Pearce et al. and Perry et al.: in 2025, AI adoption correlates **positively with software delivery throughput**, yet sustains a **negative relationship with delivery stability** when teams lack automated testing, small batch sizes, and loosely coupled architecture.

Taken together, those three studies destroy the comfortable myth that "we'll just eyeball the diff harder." Human confidence rises precisely when vigilance needs to be sharpest. Verification must therefore be **layered, deterministic, and independent of the generator's optimism**.

### Five layered defences for Loop 4

Think of Loop 4 as defence-in-depth — five complementary checks where each layer catches blind spots missed by the one before it:

| Defence layer | Concrete tool / check | What it catches reliably | What it still misses |
|---|---|---|---|
| **1. Deterministic static checks & SAST** | `ruff`, strict `mypy`, dependency & secret scanners | Style drift, type mismatches, unused suppressions, known dangerous sinks | Logic flaws, architectural violations, redirect-based SSRF |
| **2. Contract & property assertions** | Invariant tests, boundary values, idempotency & state rules | Broken edge cases, illegal transitions, double-booking, schema drift | Bugs inside mocked external clients or unstated NFRs |
| **3. Adversarial security review** | Separate evaluator session framed strictly as attacker | Second-hop SSRF, DNS rebinding, authz gaps, secret leaks in errors | Anything missing from the threat model or runtime environment |
| **4. Real transport & integration probes** | Unmocked `HTTPRedirectHandler`, test ASGI app, real SQLite/Postgres | Unsafe client defaults (`urlopen`), routing quirks, SQL dialect bugs | Long-horizon load, prod proxy headers, cloud IAM misconfigs |
| **5. Protected characterisation tests** | Guarded `tests/test_characterisation.py` (human-approval gate) | Silent regressions, loosened assertions, broken v1 API shapes | Defects in brand-new untested behaviour |

Look closely at how those five layers played out inside our own Step 2 build:

- **Layer 1 caught seven small defects immediately.** On pass 1, `ruff check .` flagged **6 issues** (one nested `if` `SIM102`, four `E501` line-length violations, and one `I001` import-order issue), while `mypy src tests` flagged **1 error** (an unused `# type: ignore[attr-defined]`). Deterministic checks cleared all seven before human review even began.
- **Layer 2 verified core invariants across 46 new tests** (baseline **43** → **89** after agent run), covering IPv4-mapped IPv6 rejection, mixed public/private DNS answers, HMAC-SHA256 signing over exact JSON bytes, omitted signature headers when secrets are empty, timeout rejection, non-2xx fail-open handling, and ensuring raw exception text or secrets never appeared in logs or `repr()`.
- **Layer 3 & Layer 4 closed the mock blind spot.** Because `WebhookNotificationAdapter` was tested with an injected fake `transport` callable, Layer 2 alone never exercised Python's real `urllib.request.urlopen()` redirect handler. Combining an adversarial security mindset ("how can an attacker who controls a valid public HTTPS URL hit `169.254.169.254`?") with a direct unit test on `_NoRedirectHandler` caught and locked down the real SSRF bypass, lifting the verified suite to **90 passed**.
- **Layer 5 proved zero regression.** Keeping `tests/test_characterisation.py` completely untouched (`git diff` empty) guaranteed that adding VIP priority and webhook support altered zero existing v1 JSON keys or default status codes.

### Separating generator and evaluator perspectives

As discussed in Chapter 11, asking the *same* agent session that just wrote a webhook adapter *"Is this code secure?"* almost always triggers agreeable reassurance — mirroring the overconfidence dynamic Perry et al. observed in humans. The session already believes its own design rationale. Instead, run your adversarial security pass in a **fresh, read-only session** (or assign it to a dedicated human security reviewer) using only the diff, the spec NFRs, and the ADR:

> *"Assume this pull request ships to production today facing hostile external inputs and malicious webhook endpoints. Find three concrete ways to violate NFR-5 through NFR-8, bypass SSRF validation, leak credentials, or trigger an unhandled exception. Do not praise the code. Cite exact file paths, lines, and standard-library defaults."*

That single separation — forcing one pass to build and a separate pass to break — flips the model's bias from confirming its own work to hunting defects.

### Avoiding assertion dilution and "test theatre"

Agents love generating hundreds of lines of tests that look impressive in a line-count summary (`604 lines` of tests in Step 2!) while quietly asserting weak properties. During Loop 4, spot-check three red flags:

1. **Tautological mocks:** tests that assert a mocked function was called with the exact arguments passed two lines earlier, proving nothing about real behaviour.
2. **Missing negative cases:** verifying that `https://hooks.example.com` succeeds without testing `http://`, `user:pass@`, `localhost`, `foo.localhost`, `::ffff:127.0.0.1`, mixed DNS responses, and `302` redirects.
3. **Weakened failure assertions:** catching `Exception` broadly or asserting `status_code in {200, 400, 500}` so a broken path still reports green.

One quick sanity test takes thirty seconds: **mentally (or literally, in a scratch branch) delete the security check or invert the core `if` condition.** If the test suite stays green, the test is theatre — tighten it before merging.

---

## 12.5 Loop 5: Delivery & Legacy Evolution (Revisits Ch 8)

Code sitting cleanly on a branch delivers zero user value, and clean greenfield features represent a small slice of real engineering careers. Loop 5 closes the cycle in two places that coding agents routinely mishandle without firm guardrails: **production deployment wiring** and **safe evolution of legacy code**.

### Automated CI/CD gates as the release membrane

In an agentic SDLC, continuous integration stops being a polite badge on a README and becomes your non-negotiable release membrane. Every pull request — human or agent-authored — must pass the same deterministic pipeline before merge or deployment:

```bash
python scripts/check_drift.py
python scripts/verify_book.py
uv run --directory examples/waitlist-app ruff check .
uv run --directory examples/waitlist-app mypy src tests
uv run --directory examples/waitlist-app pytest -q
```

Two operational habits keep that membrane effective:

- **Pin identical versions locally and in CI.** Using `uv.lock` and a pinned `.python-version` ensures an agent passing tests on Python 3.12 locally cannot silently ship syntax or stdlib behaviour that breaks on a different runtime in CI or production.
- **Keep CI fast enough that nobody bypasses it.** Sub-second AST drift checks, fast `ruff`/`mypy` passes, and offline injected transports (`pytest` ran all **90 tests in 2.28 s**!) remove the excuse to skip checks during small urgent fixes.

### Real Vercel monorepo deployment lessons (the "final 20%" in production)

Deployment configuration is a textbook example of Loop 3's final 20% colliding with Loop 5. Coding agents frequently carry outdated deployment recipes from older blog posts and documentation snippets, producing configurations that pass every offline unit test and immediately fail with `404` or build errors in production. Our own companion app (`examples/waitlist-app/`, deployed as Vercel project `sdlc-waitlist-app` from the `sldc-ai-ebook` monorepo) taught four concrete lessons worth keeping on every team's deployment checklist:

1. **Set `Root Directory` at the platform level — do not invent a fake root entrypoint.** In a monorepo where `examples/waitlist-app/` holds its own `pyproject.toml` and `uv.lock`, Vercel should be configured with `Root Directory = examples/waitlist-app`. Adding a second root `pyproject.toml` with a `[tool.vercel]` entrypoint such as `"examples.waitlist-app..."` fails because `uv.lock` lives inside the subdirectory and hyphenated folder names (`waitlist-app`) are not valid Python import paths.
2. **Avoid legacy catch-all `rewrites` in `vercel.json`.** Older FastAPI-on-Vercel tutorials routinely instruct developers (and therefore agents trained on those tutorials) to add a catch-all rewrite routing `/(.*)` to `/api/index`. Under Vercel's native FastAPI preset, that legacy rewrite destroys the incoming path — rewriting `/events` to `/api/index` and returning **`404`**. Keeping `examples/waitlist-app/vercel.json` clean (just its `$schema` declaration, zero catch-all `rewrites`) lets native routing preserve every path accurately.
3. **Pin Python and bootstrap `src/` explicitly.** Pinning `examples/waitlist-app/.python-version` to `3.12` locks the serverless runtime, and keeping a minimal `sys.path` bootstrap in `examples/waitlist-app/api/index.py` ensures the `src/` layout resolves `waitlist_app.api.app.create_app` identically in serverless cold starts and local `uv run` sessions.
4. **Respect ephemeral serverless filesystems and deploy via Git.** Vercel Python functions run with an ephemeral filesystem; local development and CI use `InMemoryEventRepository` or SQLite, while production injects a managed Postgres or libSQL adapter behind `EventRepository` (ADR 0001). Trigger production updates via Git pushes to `main` (or `vercel redeploy`) rather than running `vercel deploy --cwd examples/waitlist-app` against a project whose `rootDirectory` is already set to `examples/waitlist-app` (which double-nests the path).

Notice the common thread: **none of those four failures would ever appear inside offline `pytest` runs.** Loop 5 requires probing the real deployed preview URL — hitting `/events`, creating a draft event, confirming schema shapes, and verifying expected `401`/`404` responses — before promoting to production.

### Safely refactoring legacy systems with agents

Most working engineers spend far more weeks evolving five-year-old codebases than building spotless greenfield services. Legacy repositories are also where unguarded agents cause the worst damage: tangled functions lack type hints, subtle business quirks hide inside undocumented `if` branches, and test coverage is thin. Applying DORA's amplifier principle directly, turning an agent loose to *"clean up and modernise this module"* without a safety net invites silent regressions disguised as elegant refactors.

The safe pattern borrows directly from Chapter 8 — **write characterisation tests *before* letting an agent touch production logic** — sequenced cleanly into five small, reversible steps:

1. **Pin current observable behaviour with characterisation tests first.** Write focused tests capturing *exactly* what the legacy code returns today — status codes, JSON keys, rounding rules, sort order, error formats, even surprising quirks you plan to keep for backward compatibility. In `examples/waitlist-app/`, `tests/test_characterisation.py` locks the exact v1 key sets for `POST /events` (`id`, `title`, `capacity`, `status`, `active_seats`, `created_at`) and `POST /events/{id}/registrations` (`id`, `event_id`, `attendee_name`, `email`, `tier`, `status`, `idempotency_key`, `created_at`) plus default values (`DRAFT`, `STANDARD`, `CONFIRMED`).
2. **Guard the characterisation suite.** Put those tests behind a clear `AGENTS.md` rule and branch-protection / code-owner gate requiring human sign-off for any edit. An agent tasked with refactoring must treat `tests/test_characterisation.py` as immutable ground truth — if it fails, the refactor is wrong, never the test.
3. **Map one seam before changing behaviour.** Have the agent run in *read-only* mode to propose the smallest seam (an `Adapter`, `Repository`, or `Strategy` boundary) and draft a short ADR plus a Mermaid diagram update. Reject sweeping rewrites that touch twenty files at once.
4. **Execute behaviour-preserving refactor PRs first.** Ask the agent to extract the seam or move duplicated code (reversing GitClear's clone trend!) with **zero feature changes** in the same PR. Verify CI stays green — including the untouched characterisation suite — and merge immediately to keep batches small.
5. **Ship the new behaviour on top of the clean seam.** Only *after* the refactor is merged and stable, start Loop 1–4 for the actual feature change or quirk fix. Notice how cleanly our Step 2 VIP/webhook milestone worked *because* the Part I seams (`EventRepository`, `PromotionStrategy`, `NotificationAdapter`, `factory.py`) and `tests/test_characterisation.py` were already locked in place before the agent opened its editor.

### Closing the feedback arrow back to Loop 1

Look back at the dotted return arrow in `sdlc-five-loops.mmd`: **`Updated specs, ADRs, drift checks & telemetry → Loop 1`**. Every loop gets sharper when mistakes feed back into durable repository artefacts rather than evaporating into chat history:

- Caught a missing edge case during a spec interview? Record it as a reusable NFR check in your spec template.
- Caught a clone-sprawl pattern during Loop 2 or Loop 3? Add the canonical helper pointer to `AGENTS.md` and schedule a tiny refactor PR.
- Caught a real SSRF redirect bypass or self-reported test discrepancy during Loop 3/4? Promote the redirect check into a permanent unit test and keep the verification habit in your AI-PR checklist.
- Hit a Vercel routing `404` during Loop 5? Record the root-directory and clean-`vercel.json` rule directly in your repo's `AGENTS.md` so no future session repeats the trap.

That continuous feedback loop is what separates durable agentic engineering from one-off prompt luck. In Chapter 13, we zoom out from individual loops to the team and leadership level: economics, anti-Goodhart measurement, context-cost levers, and a concrete 30-day rollout plan.

---

## 12.6 Try This

Set aside 15–20 minutes on a repository you actively maintain and run one exercise for each end of the five-loop cycle:

1. **Run an adversarial spec interview before coding (Loop 1).** Pick your next upcoming feature ticket. Open a fresh read-only agent session, point it at your `AGENTS.md` and one relevant diagram or module, and ask it to list ten unanswered questions covering edge cases, concurrency races, idempotency, failure handling, and security NFRs. Answer the three riskiest questions explicitly in a short `docs/specs/<feature>.md` before writing any code.
2. **Audit one recent PR for clone sprawl and seam drift (Loop 2).** Pull up your last AI-assisted feature branch. Run `git diff` and count how many newly added functions duplicate validation, formatting, or error-handling logic that already existed elsewhere in the repo — and check whether any `.mmd` diagram, OpenAPI doc, or ADR drifted out of sync. Turn one finding into either a tiny feature-free refactor PR or a five-line `check_drift.py` rule.
3. **Run the AI-PR Review Checklist on a live branch (Loops 3–4).** Take one real agent-generated PR and verify three things manually against tool output: (a) confirm the exact test-count delta from `pytest` matches what the PR description claims, (b) confirm zero guarded files or test assertions were weakened, and (c) inspect the *real default configuration* of one outbound HTTP client, DB driver, or parser — asking whether an offline mock hid a redirect, timeout, or escaping bypass.
4. **Lock one legacy seam with a characterisation test *first* (Loop 5).** Choose a fragile legacy endpoint or helper with weak test coverage. Write one small characterisation test pinning its exact current input/output shape (including any ugly quirks you must keep), mark it off-limits in your prompt, and *only then* ask an agent to extract one small helper behind it without changing behaviour.
