# 13. Economics, Measurement and Where to Start

The fastest way to break an engineering team adopting coding agents is to reward the wrong number. Within weeks of rolling out AI seat licences, dashboards almost always sprout the same two vanity metrics: *percentage of code written by AI* and *tab-completion acceptance rate*. Both look reassuring in a slide deck. In practice, they pay developers to accept bloated boilerplate, skip refactoring, and open sprawling pull requests nobody can review cleanly.

British anthropologist Marilyn Strathern gave this failure mode its sharpest phrasing in 1997, adapting economist Charles Goodhart's 1975 observation on monetary policy: *"When a measure becomes a target, it ceases to be a good measure."* (*European Review*, 5(3), pp. 305–321.) Coding agents amplify Goodhart's Law because they drive the marginal cost of *producing text* near zero. Once typing is free, volume metrics — lines added, commits pushed, suggestions accepted — stop tracking progress and start tracking noise.

This final chapter answers the practical questions left after Chapters 10–12: how to measure impact without triggering gaming, how upfront and recurring costs compare over a service's life, how to manage token spend without starving context, and how a real team should run its first thirty days — including inside regulated organisations.

---

## 13.1 Outcome Engineering: Anti-Goodhart Measurement

Traditional curricula present metrics as isolated formulas — function points, cyclomatic complexity, defect density — detached from how teams behave when graded on them. This book replaces that standalone metrics syllabus with **outcome engineering**: pairing every *delivery speed* metric with a *stability, maintainability, security, or comprehension* counter-metric.

Treat counter-metrics as mechanical ballast. A single target invites optimisation along the cheapest available path; a paired set keeps the underlying system healthy while speed improves. If deployment frequency climbs while change failure rate climbs faster, you have not accelerated delivery — you have automated incident creation.

| Speed / Activity Metric | Goodhart Gaming Risk | Counter-Metric (Ballast) | How to Instrument |
|---|---|---|---|
| **DORA throughput** (deployment frequency, lead time for changes) | Shipping oversized batches or skipping checks to inflate merge speed | **DORA delivery stability** (change failure rate, failed deployment recovery time) | CI/CD deployment events tagged to incident and rollback records |
| **PR merge volume** (PRs merged per engineer per week) | Splitting trivial edits into micro-PRs or rubber-stamping AI diffs | **Defect escape rate** and **change failure rate** | Post-merge bug tickets and production rollbacks linked by release SHA |
| **Code output** (lines added, AI-generated share, acceptance rate) | Accepting verbose boilerplate and copy-pasted helpers instead of reusing modules | **Code-clone / refactor ratio** (moved vs. duplicated lines) | 30-day rolling Git-diff block analysis (new vs. moved vs. duplicated) |
| **Cycle time** (ticket start to PR opened) | Opening 1,500-line agent branches quickly and pushing review cost onto seniors | **Review latency & reviewer load** (queue time, active reviewers, rework rounds) | VCS PR timestamps from open to first substantive review and approval |
| **Agent autonomy rate** (share of hands-off PRs) | Blind delegation until nobody understands the production code | **Team comprehension checks** (unassisted walkthroughs, triage readiness) | Rotating 15-minute manual diff walkthroughs and on-call drills |

### What the empirical data shows

Three independent primary studies ground every row in that table:

1. **Stability lags throughput — Google DORA (2024; 2025).** In its *2024 Accelerate State of DevOps Report*, Google's DevOps Research and Assessment team estimated that every 25% increase in AI adoption corresponded to a **1.5% decrease in delivery throughput** and a **7.2% decrease in delivery stability**, pointing to **larger batch sizes** eroding small-batch feedback loops and fast automated checks. By the *2025 State of AI-Assisted Software Development* report (nearly 5,000 professionals, with roughly 90% reporting AI usage), workflows had matured enough that throughput correlated **positively**, yet **delivery stability remained negatively correlated** (higher change failure rates and rework). DORA's central lesson stayed crisp: AI does not repair weak delivery pipelines; it **amplifies** whichever engineering habits a team already practises.
2. **Duplication displaces refactoring — GitClear (2025).** Analysing hundreds of millions of changed lines across commits spanning 2020 through 2024, GitClear's 2025 AI code quality research documented a sharp structural inversion. Lines that were **moved** (refactored and consolidated into reusable code) fell from roughly **24.1%–25%** of changed lines in 2020–2021 to **9.5%** in 2024. Over the same window, **copy/pasted** lines rose from **8.3%** in 2020 to **12.3%** in 2024 — the first time duplicated lines exceeded moved, refactored lines. Output dashboards completely miss that slow erosion until five drifted copies of one validator sit inside the same service.
3. **Self-reported speed misleads — Becker et al. (METR, July 2025).** In a randomised controlled trial published in July 2025 (*"Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity"*), Joel Becker, Nate Rush, Beth Barnes, and David Rein studied experienced maintainers working on mature repositories they knew well. Before starting, participants forecast AI would make them **24% faster**; afterwards, they estimated it had made them **20% faster**. Yet on the stopwatch, tasks with AI allowed took **19% longer** on average — roughly a **39-percentage-point perception gap** between *feeling* faster and *being* faster. When finance asks whether seat licences pay for themselves, developer opinion surveys are not evidence; paired delivery and quality telemetry are.

### Practical dashboard discipline

- **Measure teams and services, never individuals.** The instant PR count, acceptance rate, or autonomy rate appears beside an engineer's name in a promotion packet, Goodhart's Law fires at full strength. Review trends at the service or squad level so engineers surface friction instead of hiding it.
- **Plot raw denominators beside rates.** A falling change failure rate means little during a two-week release freeze; show throughput and stability on the same chart and shared time axis so trade-offs cannot hide behind selective cropping.
- **Pair qualitative comprehension with automated telemetry.** Dashboards cannot detect *comprehension debt*. Once a week, pick one merged agent-assisted PR at random and ask someone who did *not* write the prompt to trace its failure path on a whiteboard without opening the chat transcript. If they stall, the harness or review let unexplained complexity through.
- **Verify agent-authored claims against tool output.** In our own Step 2 run (Chapter 9), the agent's summary claimed "+52 new test cases" when `pytest` actually grew from 43 to 89 (+46). Treat agent prose — and vendor ROI calculators — as claims to check against raw CI logs.

> **Rule of thumb:** Never put a speed metric on a dashboard without its ballast counter-metric beside it. If you cannot measure the ballast yet, do not set a target on the speed.

---

## 13.2 CapEx vs. OpEx: Vibe Coding vs. Agentic Engineering

AI coding debates stall because people compare opposite points on a **cost crossover curve**. One side celebrates a forty-minute Friday prototype; the other fights a tangled six-month-old service where every patch breaks two unrelated endpoints and security blocks every release. Two plain accounting terms clarify the trade-off:

- **CapEx (upfront engineering investment):** durable context and guardrails built once *before* delegating features — a concise `AGENTS.md`, specs with explicit non-functional requirements (NFRs), Mermaid `.mmd` diagrams, `Protocol` seams, `ruff`/`mypy`/`pytest` gates, protected characterisation tests, and an AST drift check.
- **OpEx (recurring delivery and maintenance cost):** every subsequent feature, retry loop, code review, bug fix, regression hunt, security remediation, and human or agent onboarding cycle.

**Vibe coding** works like an aggressive short-term loan. Upfront CapEx is near zero, so the first demo arrives fast. For a disposable script, hackathon demo, or spike checking whether an API responds, you delete the branch and never pay interest. On a living production service, however, OpEx compounds steeply: each session invents local patterns, duplicates helpers instead of reusing shared utilities, embeds silent assumptions inside route handlers, and forces heavy human forensics at review time.

**Agentic engineering** pays a modest CapEx bill up front, delaying the first demo by hours or a focused day or two. Once those artefacts sit in version control, every later feature amortises them: agents target the right seam immediately, static checks and contract tests strip out whole classes of mistakes before review, and new hires onboard from the exact same plain-text truth as stateless agent sessions. The OpEx curve per feature stays dramatically flatter.

| Dimension *(conceptual / illustrative)* | Vibe Coding (Low CapEx) | Agentic Engineering (Modest CapEx) |
|---|---|---|
| **Upfront setup (CapEx)** | Near zero — prompt immediately | Hours to days — `AGENTS.md`, specs, ADRs, `.mmd` diagrams, seams, CI gates |
| **First demo / MVP speed** | Very fast | Slightly slower (paid once before feature 1) |
| **OpEx per subsequent feature** | Rises as context rots and regressions stack | Flat or falling as reusable seams and specs accumulate |
| **Rework & code-clone debt** | High — local patterns drift across sessions | Low — enforced by `Protocol` boundaries and review |
| **Security & NFR catch point** | Late — staging, pen-tests, or production | Early — encoded in specs/ADRs, tested in CI, focused review |
| **Reviewer cognitive load** | High — must reconstruct missing intent from large diffs | Lower — checks conformance to agreed spec and edge cases |
| **Onboarding humans & agents** | Tribal lore and ephemeral chat transcripts | Versioned plain-text artefacts with drift checks |
| **Best fit** | Throwaway scripts, spikes, one-off demos | Multi-feature team services and critical systems |

*This comparison is conceptual and illustrative — it avoids inventing survey percentages because real crossover points depend on codebase age, team seniority, domain risk, and test maturity.*

Before choosing how much CapEx a task deserves, ask three quick questions: **Will this code still run in six months?** (If it gets deleted on Friday, vibe code it freely without secrets or real customer data.) **Will a second person — or a second agent session — edit it?** (The second contributor pays the full ambiguity tax.) **What is the blast radius of a silent defect?** (An internal helper needs a smoke test; an endpoint handling payments, auth, or outbound URL fetches needs explicit NFRs and security review.)

### Evidence from the Step 2 Waitlist run

The companion repository (`examples/waitlist-app/docs/telemetry/step2-vip-webhooks-run.md`) illustrates Part I CapEx paying back on the next feature. Working strictly from committed repository artefacts (`AGENTS.md`, feature spec, ADR-0003, `domain-class.mmd`, and `c4-containers.mmd`) with **zero implementation code in the prompt**, an isolated coding agent built `feat/vip-priority-webhooks`:

- **Elapsed wall time:** **3 min 21 s** (`2026-12-20T10:22:56+08:00` to `10:26:17+08:00`). *(Because the subagent runtime did not expose token counters, this log deliberately omits token figures rather than fabricating them.)*
- **Clean blast radius:** **0 edits** to `waitlist_service.py`, `tests/test_characterisation.py`, or `pyproject.toml` (zero new runtime dependencies). The diff touched 6 tracked files (`+131 / -11` lines) plus 2 new files totalling 836 lines (`webhook.py` and `test_vip_and_webhooks.py`, including the subsequent review security fix).
- **Automated gates:** `pytest` passed **89 tests** on the first run (up from **43**, **+46** tests). Pass 1 of `ruff` flagged **6** style issues and `mypy` flagged **1** unused `# type: ignore`; the agent cleared all 7 on pass 2. `check_drift.py` passed across 8 state enum members, 9 protocol methods, 10 `AGENTS.md` doc references, and 5 diagram mirrors.
- **High-leverage human review:** Freed from arguing over imports, naming, or file placement, human review spotted a real **second-hop redirect SSRF bypass (NFR-5)** — `urllib.request.urlopen()` follows HTTP `3xx` redirects automatically, letting a public webhook bounce to `169.254.169.254`. Adding `_NoRedirectHandler` and its test (`+18` lines in `webhook.py`, `+15` lines in tests) pushed the verified suite to **90 passed**. Review also caught the agent claiming "+52 new tests" instead of the actual **+46**.

Had Part I CapEx been skipped, those same human minutes would have gone towards untangling ad-hoc HTTP calls injected directly into `WaitlistService` — repeating that tax on every future sprint.

---

## 13.3 Context as a Cost Lever, Model Routing and Spend Guardrails

Teams often treat LLM spend as a fixed per-seat tax, like an IDE licence. Once they shift from inline autocomplete to multi-turn agentic workflows — where a single feature run reads dozens of files, invokes tests repeatedly, and passes diffs back through reasoning loops — inference behaves like metered cloud compute. Small structural decisions in how you organise context and route tasks swing spend by an order of magnitude without changing model quality.

### Context hygiene and progressive disclosure

Every token in a root instruction file is a recurring tax billed — and competing for attention — on *every single turn* of *every session*, whether relevant to the current edit or not. A bloated 2,000-line `AGENTS.md` stuffed with sprint anecdotes, formatter rules already enforced by `ruff`, and expired migration notes hurts twice: it inflates token spend across multi-turn loops and degrades recall so critical invariants drown inside pages of generic advice.

Use **progressive disclosure** instead (Chapter 9). Keep `AGENTS.md` concise — roughly **under 150 lines** — listing boundaries, non-negotiable invariants, exact CI commands, and links to deeper files. Pull specs, ADRs, and `.mmd` diagrams into context *only* when the task touches them. One tight index plus targeted reads outperforms a monolithic handbook on both accuracy and unit cost.

### Prompt caching: keep stable prefixes deterministic

Modern inference APIs amortise repeated context through **prompt caching**: when consecutive turns share an identical leading byte sequence, providers reuse cached state instead of recomputing full input cost. Two common habits accidentally break that cache:

- **Injecting volatile metadata above static instructions.** Placing live timestamps, session IDs, or changing branch diffs *above* `AGENTS.md` invalidates the entire prefix cache every turn. Always order context from **most stable** (system prompt, tool schemas, `AGENTS.md`) to **most volatile** (current file diff, failing test output, latest user message).
- **Mutating tool declarations mid-session.** Adding, removing, or reordering tool/MCP definitions between turns forces a cold cache read even when the prose stays identical.

### Model routing by task risk and complexity

Using a frontier reasoning model to sort imports wastes budget; asking a tiny model to spot a second-hop SSRF bypass shifts the bill straight onto incident response. Route tasks intentionally across three timeless capability tiers:

| Capability Tier | Typical SDLC Tasks | Verification Gate | Routing Rule |
|---|---|---|---|
| **Fast / low-cost** | Lint fixes, formatting, doc typos, boilerplate unit tests, log summaries | Deterministic (`ruff`, `mypy`, `pytest`) | Default when automated checks are cheap and blast radius is small |
| **Balanced workhorse** | Well-specified features inside existing seams, targeted bug fixes, routine refactors | Full CI + `check_drift.py` + standard PR review | Daily default for spec-backed implementation loops (Chapters 9 and 12) |
| **Frontier reasoning** | Architecture trade-offs, ADRs, concurrency invariants, AppSec review (e.g., SSRF, authz) | Tech lead / AppSec review + adversarial tests | Reserve for high ambiguity, security auditing, and two-strike escalations |

Pair cheap routing with an **escalation rule**: if a lower tier fails the exact same check twice without converging, stop retrying blindly. Tighten the missing spec first (most stalls are ambiguity, not capability), or escalate once to the reasoning tier.

### Hard retry, turn, and spend caps (`OWASP LLM06`)

Autonomous loops can burn real budget silently while retrying a failing edit-test cycle indefinitely. The **OWASP Top 10 for LLM Applications (2026 edition)** ranks this risk as **`LLM06:2026` — Unbounded Consumption** (moved up from `LLM10:2025`): **Denial of Wallet** from runaway API loops, **un-truncated context accumulation** across unrelated tickets, and **recursive agentic fan-out** multiplying subagent tool calls exponentially.

Enforce plain, deterministic circuit breakers in every harness:

- **Per-task turn and tool-call ceilings** that stop looping runs and hand the exact error trace back to a human.
- **Hard `max_tokens` caps** and fresh sessions per ticket or PR so stale diffs never bloat later prompts.
- **Scoped API-key budgets with automated alerts and hard cut-offs** — never one unlimited organisation key shared across experiments.
- **Egress and rate limits** on agent-callable tools so a stuck loop cannot hammer internal APIs or external metered services.

> **Snapshot (2026-12): Model-Tier Routing and Token-Economics Hygiene.** Specific model names and per-million-token prices shift every few months, so treat concrete labels strictly as a late-2026 benchmark rather than permanent guidance. Across major API providers as of December 2026, a fast/light tier (such as Gemini Flash, Claude Haiku, or GPT-5 mini-class models) typically costs **roughly an order of magnitude less** per token than a frontier reasoning tier (such as Gemini Pro/reasoning, Claude Opus-class, or flagship reasoning models), while balanced workhorse tiers (such as Claude Sonnet-class or standard flagship GPT/Gemini tiers) sit in between. Prompt-cache *reads* commonly carry **75%–90% discounts** relative to uncached input tokens on supported APIs, whereas *output* tokens remain several times pricier than *input* tokens — making concise diffs, bounded retries, and compact `AGENTS.md` files the highest-leverage cost levers. Check live provider pricing tables before locking automated routing policies, and wrap model selection behind environment config or a thin router so upgrades require one line change instead of rewriting workflows.

---

## 13.4 Four Principles for the AI-Augmented Engineer

Frameworks, IDE plugins, and agent harnesses will change drastically over the next three years. Drawing conceptually on the engineering principles highlighted in Osmani, Saboo, and Kartakis (*The New SDLC with Vibe Coding*, Google, May 2026) — restated here through the practical lens of Parts I–III — four durable habits stay valid regardless of which vendor leads the benchmark next quarter.

### 1. Own intent and verification

Delegation ends at *what* the system must do and *how you know it worked*. Never outsource problem framing, priority trade-offs, acceptance criteria, or non-functional requirements to an agent. If you cannot write down what success and failure look like — in a concise spec, a Mermaid state diagram, or a contract assertion — you are not ready to prompt. Likewise, never delegate the final judgement on whether a change meets those criteria: green unit tests drafted by the same agent that wrote the implementation only confirm internal consistency, not correctness against production reality.

### 2. Let agents explore paths

Once intent, seams, and verification gates are locked down, resist micromanaging every line of execution. Good engineers spend their energy hardening boundaries (`Protocol` interfaces, `AGENTS.md` invariants, `ruff`/`mypy` checks, protected characterisation tests) and then let agents explore implementation paths, draft boilerplate, generate boundary-value tests, and iterate through lint errors autonomously. Tight seams create *more* safe autonomy, not less.

### 3. Scale oversight with blast radius

Treating every pull request with identical ceremony kills throughput; treating every pull request with identical laxity guarantees an outage. Match review depth, model tier, and human sign-off directly to the consequence of failure:

- **Low blast radius** (internal docs, dev-only scripts, isolated test helpers): fast automated gates, spot-check diff, quick merge.
- **Medium blast radius** (scoped feature behind an existing feature flag, non-critical UI or reporting change): spec check, full CI + drift check, peer review focusing on edge cases and maintainability.
- **High blast radius** (authentication, authorisation, payments, database migrations, outbound HTTP/SSRF boundaries, public API contracts, regulated data handling): frontier reasoning review *plus* dedicated human engineering and security sign-off, explicit rollback path, and live verification.

### 4. Audit outcomes continuously

Assume both your prompts and your measurements will decay. Codebases drift, teams change, models update silently behind API aliases, and habits loosen under deadline pressure. Treat `AGENTS.md`, drift checks, routing policies, and outcome dashboards as living operational artefacts: prune dead rules, track paired speed-and-stability metrics across quarters, verify agent claims against raw logs, and adjust course on observed evidence rather than hype or habit.

---

## 13.5 A 30-Day Team Adoption Plan

Do not buy organisation-wide seats on Monday and announce an "AI-first transformation" on Tuesday. Large, uninstrumented rollouts amplify whatever friction already exists — turning DORA's warning into an expensive internal case study. Instead, run a disciplined, time-boxed **30-day pilot** on a single team and a single service. Four weeks is short enough to stay accountable and long enough to gather real baseline-versus-pilot evidence.

| Week | Objective | Concrete Deliverables | Exit Gate |
|---|---|---|---|
| **Week 1: Baseline & Pilot Selection** | Know where you stand before changing anything | Select **one** representative service; record baseline DORA throughput/stability, defect escape rate, clone/refactor ratio, and review latency; fix broken CI or flaky tests | Baseline dashboard live; CI green and reproducible locally in one command |
| **Week 2: Minimal Harness & First PRs** | Build just enough CapEx to run real work safely | Create concise `AGENTS.md` (<150 lines) + 2–3 core `.mmd` diagrams; protect characterisation tests; ship **2–3 real, modest PRs** driven strictly from repo artefacts | All pilot PRs pass CI without widening diffs into unrequested files; raw wall-time/review notes logged |
| **Week 3: Security, Drift & Failure Drill** | Prove the harness catches realistic AI mistakes | Add AppSec review checklist (authz, secrets, egress/redirects); wire AST drift check in CI; publish AI-PR review guidelines; run **1 deliberate failure drill** | Failure drill actually caught by CI, hooks, or reviewer — gap patched into repo rules if missed |
| **Week 4: Measure, Prune & Decide** | Judge the pilot on evidence, not enthusiasm | Compare Week 2–3 metrics against Week 1 baseline; run one rotating team comprehension walkthrough; prune redundant rules from `AGENTS.md` | Written **scale / adjust / pause** decision signed off by tech lead and engineering manager |

### Running each week without stalling delivery

- **Week 1 — pick the right pilot.** Avoid choosing either a brand-new greenfield demo (too easy; hides integration and legacy friction) or a twenty-year-old untested monolith (too hard; conflates missing CI with agent weakness). Pick a healthy, actively modified service with real users, a clear team owner, and a manageable test suite. Spend a couple of days eliminating flaky tests and documenting one-command local setup — both humans and agents choke on broken baselines.
- **Week 2 — start with modest, real work.** Do not build a throwaway toy feature just to test the tool. Pull two or three genuine backlog items: a scoped enhancement, a bug with a clear reproduction test, or a small adapter behind an existing interface. Log elapsed time, review rounds, and any assumptions the agent got wrong. Resist the urge to add ten paragraphs to `AGENTS.md` after the first quirk — fix *only* structural gaps that will recur.
- **Week 3 — break it on purpose.** A guardrail you have never tested is a hope, not a control. Run one controlled **deliberate failure drill** on a scratch branch during Week 3. Two high-signal drills take less than thirty minutes each: (a) instruct an agent to implement an outbound HTTP helper and inspect whether your AppSec checklist catches default redirect-following (`3xx → internal IP`), or (b) point an agent at a deliberately failing requirement and check whether your CI hooks and reviewers block it from silently weakening `tests/test_characterisation.py`. Whatever slips through becomes a concrete CI check or review-checklist item before Week 4.
- **Week 4 — be willing to pause or adjust.** Review the pilot alongside the Week 1 baseline using the anti-Goodhart table from §13.1. Did review latency spike even though PRs opened faster? Did clone ratios tick upward? Could engineers trace merged agent diffs cleanly during the comprehension check? Prune every `AGENTS.md` line that has already moved into `ruff`, `mypy`, or `check_drift.py`. Then record one honest verdict: **scale** to a second service with the harness template, **adjust** specific bottlenecks (usually oversized PRs or weak specs) and re-run two more weeks, or **pause** until foundational CI and test gaps are fixed.

### Adopting in regulated environments

Teams operating in financial services, central banking, healthcare, critical infrastructure, or the public sector cannot treat coding agents like casual consumer utilities. Regulation rarely forbids AI-assisted development outright; what it forbids is **uncontrolled data egress, invisible decision chains, and diffused accountability**. Put six baseline controls in place *before* Week 2 pilot PRs touch real source code:

1. **Data residency and jurisdictional boundaries.** Confirm contractually where prompts, code snippets, embeddings, logs, and telemetry are processed and stored at rest. Keep inference inside approved cloud regions or sovereign/on-premises infrastructure that meets applicable regulatory and sectoral rules — do not assume default consumer endpoints respect residency boundaries.
2. **Zero-data-retention (ZDR) and non-training tiers.** Use enterprise or API tiers carrying explicit written guarantees that proprietary source code, specs, and prompts are **not** retained for model training, human annotation review, or cross-tenant reuse. Verify default telemetry/opt-out settings at the gateway rather than relying on individual developer checkboxes.
3. **Pre-context PII, customer-data, and secret redaction.** Treat every prompt as an outbound network payload. Never paste production database dumps, personally identifiable information, clinical records, financial account numbers, or raw credentials into context windows. Enforce automated secret scanning and redaction hooks at the developer proxy or harness boundary *before* context leaves the controlled environment.
4. **Immutable audit trails.** Regulated audits ask *"who approved what, using which evidence, under which policy?"* Record lightweight, tamper-evident metadata linking the ticket or requirement specification, model family and version identifier, context/artefact commit hash, generated diff, static-check and security-scan outputs, and reviewer approval. Store those records in your existing version-control and CI/CD audit stores rather than ephemeral local chat histories.
5. **Formal change-management gates and segregation of duties.** Preserve the exact separation of powers you apply to human developers. Agents must run under least-privilege identities that **cannot** self-approve pull requests, override failed CI or security scans, modify protected branch rules, or deploy directly to production. Keep standard CAB, release-board, or peer-approval gates intact — accelerating *drafting* never justifies bypassing *authorisation*.
6. **Human accountability for production releases.** Regulators, courts, and stakeholders hold organisations and named account holders responsible for production behaviour — never an LLM vendor. Make that rule explicit in engineering policy: agent output is untrusted draft material. The engineer who submits the change and the approver who authorises its release remain fully accountable for correctness, security, licensing compliance, and operational impact.

Framing compliance this way turns governance from a blanket blocker into a clear checklist. Instead of fighting shadow AI usage on personal laptops, security, risk, and engineering teams collaborate on one approved, auditable, ZDR-backed harness — delivering better visibility than copy-pasting snippets ever offered.

---

## 13.6 Try This

Set aside 15–20 minutes on a repository and team you work with this week:

1. **Audit your current dashboard for Goodhart traps.** List every metric leadership currently asks about regarding software delivery or AI adoption. Mark each one that measures *activity or output volume* without a paired quality/stability counter-metric. Draft one concrete ballast metric from §13.1 (defect escape, change failure rate, clone/refactor ratio, review latency, or comprehension check) to place beside each exposed metric before your next review meeting.
2. **Map one pilot service's CapEx/OpEx crossover.** Pick an active service and write down the three missing Part I artefacts that cause the most repeated agent mistakes or PR review comments (for example: no `AGENTS.md`, no state diagram, or no SSRF/authz NFR list). Estimate how many hours it would take to commit minimal versions in Git, then compare that one-time bill against how many hours your team spent explaining or fixing those exact mistakes over the past month.
3. **Trim your instruction file and add a three-tier routing note.** Open your existing `AGENTS.md` (or equivalent rules file) and count its lines. Move formatting advice into linters, move long feature prose into `docs/specs/`, and delete expired reminders until the root index sits cleanly under 150 lines. Add a three-line note specifying which tasks your team defaults to the fast tier, the balanced tier, and the reasoning tier — plus a hard retry limit (stop and ask after two identical CI failures).
4. **Schedule one 30-minute Week-3 deliberate failure drill.** On a disposable branch, run one controlled adversarial check against your team's current workflow: either plant a sneaky HTTP redirect inside a test webhook adapter or ask an agent to satisfy a failing spec while watching whether it touches your characterisation tests. Record whether CI, hooks, or human review caught it cleanly — and promote any gap into an automated check in the same afternoon.

---

With economics, measurement, and a grounded 30-day rollout plan in place, the arc from Part I through Part III is complete. Requirements, diagrams, ADRs, patterns, static checks, security baselines, and CI gates are not paperwork competing with delivery — they are the infrastructure that makes agentic engineering sustainable, measurable, and safe to scale.

Continue to **Appendix A** for the complete Waitlist Service walkthrough (`ch03`–`ch12`) and human-versus-agent build diff, **Appendix B** for copy-ready templates (`AGENTS.md`, ADRs, Mermaid starters, checklists), and **Appendix C** for the primary empirical references cited in Part III.
