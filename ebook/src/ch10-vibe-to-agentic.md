# 10. From Vibe Coding to Agentic Engineering

It usually starts on a Tuesday afternoon with a demo everyone loves. A developer opens a fresh editor, types four sentences into a chat pane, accepts three hundred lines of plausible Python, nudges a button colour, pastes back one traceback, and watches a working prototype load in the browser before dinner. Three hours of effort have produced something that used to take two sprints. Screenshots hit Slack. Someone in product asks, "Can we put twenty pilot customers on this next Monday?" Someone else says, "Wait — how hard could it be to plug in billing and our SSO?"

Then the three-week maintenance swamp begins. Nobody remembers why authentication checks live in three different route handlers instead of one dependency. A database write silently ignores idempotency when two browser tabs submit at the same millisecond. Deleting an unused helper breaks a test fixture that was never actually asserting the behaviour its name promised. Worse, when the team asks the coding assistant to fix one bug, it patches the symptom inside the nearest file, introduces a subtle duplicate state transition two modules away, and cheerfully announces that all tests pass — because it loosened the failing assertion instead of repairing the contract.

Every working engineering team has seen that arc. The failure was not using AI on Tuesday afternoon, nor building a rough prototype. The failure happened on Wednesday morning, when the team promoted a **vibe-coded artefact** — built for discovery under loose constraints — into a **production system** without switching operating models.

Part II showed how your SDLC artefacts (`AGENTS.md`, specs, ADRs, Mermaid diagrams, and contract tests) become machine-readable context. Part III steps up to the operating model around them: the five rungs of assistance, the boundary between vibe coding and agentic engineering, the shift from syntax to intent and verification, and the empirical productivity evidence.

---

## 10.1 The Ladder of Assistance

"AI-assisted development" gets treated as a single switch: either a team uses AI or it does not. In practice, there is a vast operational gap between accepting a three-token autocomplete suggestion and delegating an isolated feature branch to a repository-scale agent. Most friction in engineering teams stems from applying habits from Rung 1 while operating a tool at Rung 4.

It helps to think of AI adoption as a **five-rung ladder of assistance**, ordered by how much codebase state the system can inspect, how many files it can change autonomously, and how far human oversight steps back from the keystroke:

1. **Rung 1 — Inline autocomplete.** The tool reads the current file (plus a narrow slice of open tabs) and proposes the next token, line, or short block while you type. You keep full architectural control, stay in flow, and review every line in real time as you hit Tab or Escape. The failure mode is micro-complacency: accepting a subtly inverted boolean condition, an outdated library parameter, or a copy-pasted edge case because the suggestion looks stylistically fluent.
2. **Rung 2 — Chat and Q&A.** You ask questions in a side panel or browser window, pasting snippets, stack traces, or schema excerpts to brainstorm approaches, explain unfamiliar code, or draft isolated functions. Nothing touches the repository until you manually copy, edit, and verify it. That friction is both a tax and a safety valve: you remain the integration layer, which catches bad assumptions early, yet you also burn cognitive energy re-explaining your system's boundaries in every new thread.
3. **Rung 3 — Single-file edit.** The assistant edits an entire function, test module, or configuration file directly in place, driven by a local instruction and immediate surrounding context. Diffs are still small enough to read line by line inside your editor. The typical failure mode is *local optimisation*: the code inside that one file becomes cleaner or satisfies the prompt, while silently drifting away from a shared `Protocol`, duplicating an existing utility, or violating an architectural rule defined three directories up.
4. **Rung 4 — Multi-file repository agent.** The agent searches the repository, reads specs and diagrams, plans a cross-cutting change across domain code, adapters, wiring, and tests, invokes terminal tools (`ruff`, `mypy`, `pytest`), inspects failures, and iterates until checks pass. Here you stop writing implementation lines and start reviewing diffs, contracts, and test evidence. The failure mode shifts sharply from syntax errors to **boundary drift**: silent architectural shortcuts, invented dependencies, weakened assertions, or subtle security defaults hiding inside plausible diffs that pass every unit test.
5. **Rung 5 — Supervised multi-agent factory.** Multiple specialised or isolated agents run concurrently — typically in separate Git worktrees or sandboxes — splitting implementation, evaluation, security auditing, documentation sync, and triage against shared repository contracts and CI gates. Humans operate as system designers and exception handlers rather than line-by-line typists. The failure mode becomes **systemic governance risk**: compounding unreviewed diffs, comprehension debt where no human understands how subsystems fit together, runaway token or compute spend, and Goodharted metrics that optimise for PR volume instead of verified outcomes.

| Rung | Assistance mode | Human role | Context required | Typical failure mode | Ideal task |
|---|---|---|---|---|---|
| **1** | Inline autocomplete | Author typing every decision | Current file, cursor vicinity, open tabs | Accepting fluent micro-bugs (inverted conditions, wrong defaults) | Boilerplate, repetitive mappings, idiomatic loops, unit-test stubs |
| **2** | Chat / Q&A | Integrator and manual verifier | Pasted snippets, tracebacks, small schemas | Context omission, copy-paste drift, stale library advice | Exploring trade-offs, explaining legacy code, drafting SQL or regexes |
| **3** | Single-file edit | Line-by-line diff reviewer | Target file plus direct imports / sibling tests | Local optimisation; ignoring wider repo conventions or shared helpers | Focused refactors, adding edge-case tests, docstrings, isolated bug fixes |
| **4** | Multi-file repository agent | Spec writer, boundary setter, PR reviewer | `AGENTS.md`, specs, ADRs, `.mmd` diagrams, runnable checks | Boundary drift, unapproved dependencies, hidden security defaults, test tampering | Well-specified features fitting existing seams, migrations, test harnesses |
| **5** | Supervised multi-agent factory | Architect, harness engineer, gatekeeper | Versioned contracts, sandboxes, CI hooks, independent evaluator agents | Comprehension debt, unreviewed change storms, metric gaming, blast-radius leaks | Parallel backlog execution, repo-wide upgrades, continuous audit/triage loops |

Notice the progression across the third and fourth columns. Moving up a rung does *not* reduce the amount of context required; it **multiplies** it. At Rung 1, your own brain supplies the system architecture, naming conventions, and security model while the tool fills in local syntax. By Rung 4, the model is making dozens of coupled file edits without reading your mind, so every unspoken constraint has to live in version control or be caught deterministically by tooling.

That explains why jumping straight from Rung 1 to Rung 4 backfires. Teams install a multi-file agent on Monday, change nothing about their repository — no `AGENTS.md`, no architecture diagrams, no characterisation tests, no strict type-checking — and wonder why the diffs look messier than autocomplete. Higher rungs demand *stronger* **harness engineering** and Part I artefacts. Chapter 11 unpacks Rung 5 in detail; for now, treat the ladder as a diagnostic: match the task to the rung, and confirm your repo context supports it before climbing.

---

## 10.2 The Vibe-Coding vs. Agentic-Engineering Spectrum

Few phrases in software engineering polarised practitioner debates as quickly as **vibe coding** — steering an AI tool through natural-language prompts, running the result, judging primarily by whether the behaviour looks right, and deferring deep code inspection. Critics dismissed it as reckless; enthusiasts declared traditional engineering obsolete. Both camps missed the more useful framing: vibe coding and agentic engineering are not warring ideologies, they are opposite ends of a **rigour-versus-speed spectrum**, and competent teams use both deliberately.

In *The New SDLC with Vibe Coding* (May 2026), Addy Osmani, Shubham Saboo, and Sokratis Kartakis frame this transition conceptually as a shift from ad-hoc prompt-and-accept workflows towards disciplined, context-rich, verification-driven engineering across the lifecycle. Put in plain shop-floor terms, the distinguishing question is never "did an AI write the code?" It is **whether correctness is judged by intuition and demos, or by explicit contracts and repeatable verification**.

### Where vibe coding genuinely wins

Let us be candid: insisting on full ADRs, C4 diagrams, strict `mypy` gates, and multi-stage security reviews for *every* line of software is cargo-cult engineering. Speed of learning beats architectural permanence whenever the cost of throwing code away is lower than the cost of designing it to survive. Vibe coding shines in four common situations:

- **Spikes and feasibility probes.** Testing whether a PDF parser handles scanned tables, or whether WebSockets clear a corporate proxy, rarely warrants a repository layer up front. A 30-minute vibe-coded script answers the question and gets deleted once the decision lands in an ADR.
- **Hackathons and discovery prototypes.** Early validation tests a workflow hypothesis with real users, not horizontal scaling. When nine out of ten ideas die after interviews, heavy upfront engineering burns runway on dead code.
- **One-off internal utilities.** Converting an awkward CSV into a JSON fixture once, inspecting anomalies locally, or drafting a throwaway benchmark — provided it never runs unattended against production credentials or customer PII — legitimately favours speed over ceremony.
- **UI and interaction exploration.** Comparing layouts, spacing, breakpoints, or chart encodings is faster interactively in a live preview than specifying every pixel beforehand.

Here **the code is disposable**. The mistake is failing to label it disposable — letting Friday's demo quietly become Monday's backend.

### Where production software crosses the boundary

The crossover happens the moment failure stops being free. Once code acquires real users, service-level commitments, regulated or personal data, external integrations, or multiple developers maintaining it across quarters, the economics invert completely. Unverified speed creates hidden debt whose interest rate compounds on every subsequent change.

At that boundary, **agentic engineering** takes over. Code may still be generated largely by models, often faster than a human could type it, yet the surrounding discipline looks unmistakably like mature software engineering:

| Dimension | Vibe coding (discovery mode) | Agentic engineering (production mode) |
|---|---|---|
| **Primary goal** | Learn fast; validate an idea or explore an interface | Deliver maintainable, verifiable behaviour under constraints |
| **Source of truth** | Chat history and visual inspection of running output | Versioned specs, ADRs, Mermaid diagrams, schemas, and tests |
| **Acceptance criterion** | "Looks right in the browser / ran on my sample file" | Deterministic CI gates (`ruff`, `mypy`, `pytest`, drift & security checks) plus human review |
| **Blast radius control** | None or ad-hoc local testing | Explicit boundaries, least-privilege sandboxes, guarded files, rollback paths |
| **Dependency policy** | Whatever package the model suggests first | Deliberate approval; prefer stdlib or vetted dependencies |
| **Lifespan assumption** | Hours to days; expect to rewrite or discard | Months to years; multiple humans and agents will modify it |
| **Failure handling** | Paste traceback back into chat and re-run | Root-cause analysis, regression test, invariant update in `AGENTS.md` or ADR |

Watch for **four hard tripwires** that tell you a codebase has crossed from vibe coding into agentic engineering:

1. **External users or SLAs.** Someone outside your immediate team expects uptime, predictable latency, or accurate state transitions.
2. **State persistence and money or trust.** Writes mutate durable records, trigger irreversible side effects (emails, webhooks, billing), or handle authentication and authorisation.
3. **Regulated, confidential, or customer data.** Privacy rules, audit trails, secret hygiene, and outbound egress controls (such as SSRF defence) stop being optional niceties.
4. **More than one maintainer or more than one week.** If a teammate — or your own future self next month — must safely modify the code without reading a lost chat transcript, intent must live in the repository.

You do not need a grand committee to enforce this boundary. Many strong teams adopt a crisp **two-lane convention**: create discovery prototypes in a clearly labelled `spikes/` directory or throwaway repository with a hard expiry date and fake data only. If a prototype earns production investment, you **extract the validated spec** (what worked, what users actually needed, what failed), throw away or quarantine the spike code, and rebuild cleanly inside the real repository using Part I artefacts and Part III guardrails. Keeping the *learning* while discarding the *accidentally wired code* captures the upside of vibe coding without inheriting the swamp.

---

## 10.3 From Syntax Translation to Intent and Verification

Ask a veteran engineer what they actually did before AI coding assistants arrived, and an honest answer breaks into two distinct activities. Roughly half the day went into **engineering judgement**: deciding system boundaries, decomposing trade-offs, naming domain concepts, modelling failure modes, weighing security invariants, and figuring out how to verify correctness. The other half went into **syntax translation**: turning those mental decisions into valid Python, SQL, FastAPI boilerplate, mocking syntax, imports, and config files character by character.

The enduring shift brought by modern coding agents is not that software engineering disappeared. It is that **syntax translation collapsed towards zero marginal cost**, leaving intent specification, boundary design, and verification as the entire bottleneck.

Think of what changes in a concrete codebase like `examples/waitlist-app/`. When we added VIP priority waitlist promotion (UC-5) and signed outbound webhooks (UC-6), almost none of the real engineering risk lived in writing Python syntax:

- Writing `min(waitlisted, key=lambda reg: (0 if reg.tier == AttendeeTier.VIP else 1, reg.seq if reg.seq is not None else float("inf"), reg.created_at, reg.id))` inside `VipPriorityPromotionStrategy` is straightforward for any competent developer — and equally straightforward for a coding agent. What actually mattered was **deciding beforehand** that promotion policy belongs behind the `PromotionStrategy` protocol (ADR-0002), that `PROMOTION_STRATEGY` defaults to `"fifo"` rather than silently changing production order, and that invalid config values fail loudly with `ValueError` instead of falling back silently.
- Writing `hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()` is a one-liner you can look up in ten seconds. What mattered was specifying **NFR-6** precisely enough that the signature runs over the *exact UTF-8 JSON bytes transmitted*, that the header is omitted cleanly when `secret` is empty, and under **NFR-8** that neither `secret` nor raw API keys ever leak into warning logs when an adapter raises an exception.
- Writing `urllib.request.urlopen()` compiles cleanly, passes linting, and works happily against fake test doubles. What mattered was recognising the **verification oracle gap** in **NFR-5**: Python's standard HTTP client silently follows `301`/`302`/`303`/`307`/`308` redirects, meaning a public HTTPS webhook could pass `validate_webhook_url()` on hop one and bounce straight into `http://169.254.169.254/latest/meta-data/` on hop two. Closing that vulnerability required writing `_NoRedirectHandler(urllib.request.HTTPRedirectHandler)` and testing redirect handling directly — an act of security scepticism, not typing speed.

When typing gets cheap, every weak habit in an organisation gets amplified rather than hidden. Three old problems suddenly show up in high definition:

**1. Ambiguous intent becomes instantaneous debt.** Before agents, a vague Jira ticket got stalled in Slack clarifications while a human slowly typed out the first draft; the slowness of coding gave you accidental thinking time. With a Rung 4 agent, a two-sentence prompt turns into 600 lines of confident, committed code in three minutes. If you skipped stating whether webhook timeouts should fail open or roll back the seat reservation (NFR-7), the agent chooses silently, writes tests locking in its guess, and hands you a plausible green PR encoding the wrong business rule.

**2. Unstated invariants get violated politely.** Coding agents do not ignore rules out of malice; they simply cannot obey constraints that live only in a senior engineer's head. Inside `examples/waitlist-app/`, nothing in Python prevents a developer or agent from importing `sqlite3` directly inside a FastAPI route handler, changing `WaitlistService` to hard-code VIP sorting, or rewriting `tests/test_characterisation.py` when a contract breaks. Those boundaries hold only because `AGENTS.md` states them explicitly, `ruff`/`mypy`/`check_drift.py` inspect them mechanically, and human reviewers treat guarded files as red lines.

**3. Reading and verifying outgrow writing.** Historically, writing code took longer than reading a teammate's diff, so reviews stayed loosely coupled to coding throughput. Now a single engineer can generate more diffs in an afternoon than three peers can carefully review. That forces **verification oracles** — automated contract tests, property assertions, strict static typing, drift checks, and explicit acceptance criteria — to carry far more weight than they ever did. If your only verification strategy is "eyeball the diff when I have time," you will rubber-stamp bugs straight into `main`.

Notice how this shift reorganises the day-to-day craft for every role on the team:

- **Developers** move up from typing implementations towards **designing seams, writing crisp constraints, building deterministic verification harnesses, and auditing diffs for subtle failure modes** (concurrency, authz, redirect handling, resource leaks, silent defaults).
- **Business analysts and product owners** gain disproportionate leverage: crisp use cases, explicit edge-case flows, MoSCoW scope cuts, and measurable NFRs (from Chapter 3) stop being passive handoff documents and start feeding directly into implementation loops and acceptance tests.
- **Tech leads and architects** spend less time policing style nits in PRs and more time curating repository context (`AGENTS.md`, ADRs, Mermaid diagrams), separating guarded contracts from changeable adapters, and watching whether the team's AI speed is converting into durable outcomes or just larger queues of rework.

None of that makes foundational computer science or software design obsolete. On the contrary, it raises the floor on judgement: to spot when an agent silently swallows a timeout, mixes I/O into a domain layer, introduces an N+1 query, or leaves a second-hop SSRF hole open, you still have to *understand* how HTTP clients, transactions, state machines, and type systems actually behave. Cheap syntax makes engineering judgement *more* visible, never less.

---

## 10.4 The Productivity Paradox: Reconciling the Primary Evidence

Talk to two engineering directors about AI coding tools over lunch and you might swear they are living in different industries. One reports teams shipping features noticeably faster and onboarding juniors in half the time. The other tells you their senior maintainers are exhausted, pull requests take longer to stabilise, and throughput barely moved.

The surprising truth is that **both directors are probably right** — and the primary empirical literature explains exactly why. Before drawing conclusions from vendor marketing decks or social-media anecdotes, let us put three landmark peer-reviewed and preprint randomised controlled trials (RCTs) side by side.

### Three primary studies, three different contexts

**Study 1 — Peng, Kalliamvakou, Cihon & Demirer (2023):** *The Impact of AI on Developer Productivity: Evidence from GitHub Copilot* (arXiv:2302.06590). In one of the earliest controlled experiments on professional developers, 95 participants implemented a **greenfield HTTP server in JavaScript from scratch**, randomised into treatment (with GitHub Copilot) and control (without). The treatment group completed the task **55.8% faster** (~71 minutes on average versus ~161 minutes for control), with the largest relative gains showing up among less-experienced programmers and developers spending less time searching documentation for unfamiliar syntax.

*What this proves — and what it bounds:* On a clean, self-contained greenfield task with zero legacy architecture, zero cross-team coordination, and unambiguous requirements, AI autocomplete removes huge amounts of syntax lookup and boilerplate typing. What it does *not* simulate is modifying a ten-year-old production service with strict invariants, custom internal libraries, and picky code reviewers.

**Study 2 — Cui, Demirer, Jaffe, Musolff, Peng & Salz (2024; published in *Management Science*, 2026):** *The Effects of Generative AI on High-Skilled Work: Evidence from Three Field Experiments with Software Developers.* Moving out of the lab and into live corporate workflows, the researchers ran field RCTs inside **Microsoft, Accenture, and an anonymous Fortune 100 electronics manufacturer**, analysing **4,867 software developers** during ordinary day-to-day work. Developers randomly assigned access to GitHub Copilot completed roughly **26.08% more** tasks (pull requests / assigned work items) than the control group. Crucially, the gains were **not uniform**: adoption and productivity improvements were heavily concentrated among **less-experienced developers**, narrowing the output gap relative to longer-tenured peers.

*What this proves — and what it bounds:* Real corporate work contains plenty of bounded, moderately routine tickets where AI coding assistance delivers meaningful, measurable throughput gains — especially for developers still climbing the steep part of the language, framework, or codebase learning curve. Note, however, that *task completion counts* measure throughput in corporate pipelines where many tasks are smaller or partially standardised, and where senior engineers may already carry heavy review, design, and context-switching loads.

**Study 3 — Becker, Rush, Barnes & Rein (METR, July 2025):** *Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity* (arXiv:2507.09089). Then came the result that stunned the industry. METR recruited **16 experienced open-source developers** working on **mature repositories** they already knew intimately (averaging **5 years** of prior familiarity per project) and assigned **246 real-world tasks** randomly to allow or disallow early-2025 AI tooling. Before starting, developers predicted AI would make them **24% faster** (and external ML and economics experts predicted even larger speedups). In reality, tasks where AI was allowed took **19% longer** to complete. Most strikingly, even *after* finishing those slower tasks, developers still estimated that AI had made them **20% faster** — a roughly **39-percentage-point perception gap** between how fast they *felt* and how fast the stopwatch actually ran.

| Primary study | Setting & sample | Task & codebase profile | Measured outcome | Experience / perception finding |
|---|---|---|---|---|
| **Peng et al. (2023)** | Lab RCT; **95** professional developers | Greenfield HTTP server in JS from scratch | **55.8% faster** (~71 min vs. ~161 min) | Larger gains for less-experienced developers overcoming syntax/boilerplate |
| **Cui et al. (2024 / 2026)** | Field RCTs (Microsoft, Accenture, Fortune 100); **4,867** developers | Ordinary enterprise tickets & pull requests | **~26% more** completed tasks (**26.08%**) | Gains concentrated among less-experienced developers |
| **Becker et al. (METR, July 2025)** | Field RCT; **16** experienced OSS developers, **246** real tasks | Mature repos; avg. **5 yrs** prior familiarity | **19% longer** when AI was allowed | Predicted **24% faster**; estimated **20% faster** afterward (~**39-point perception gap**) |

### Why the sign flips: four mechanisms behind the paradox

Those three numbers (`-55.8%` time, `+26%` tasks, `+19%` time) do *not* contradict each other once you control for what changed across the studies. Four structural mechanisms explain why AI flips from an accelerator into a drag:

1. **Context depth and tacit conventions.** In a greenfield HTTP server (Peng et al.), the entire specification fits in one prompt and standard web patterns apply everywhere. In a mature open-source repository maintained for five years (METR), correctness hinges on unwritten invariants, subtle internal APIs, edge-case history, and maintainer taste that live outside any single file. If that context is *not* encoded in durable repo artefacts, the developer spends more time steering, correcting, and rejecting hallucinated approaches than they would have spent typing the patch directly.
2. **Codebase maturity and verification strictness.** Prototype code accepts "mostly works." Mature OSS repositories enforce high bar reviews, narrow diffs, backwards compatibility, and zero unapproved dependencies. The higher the quality bar — and the tighter the repo's implicit contract — the larger the share of AI-generated drafts that require heavy rework, backtracking, or careful line-by-line auditing.
3. **Developer familiarity (tacit fluency vs. ramp-up help).** When a developer is still learning a framework, syntax, or unfamiliar service (Cui et al.'s less-experienced cohort), AI replaces slow searching and blank-page paralysis with immediate momentum. When a maintainer already holds the mental map of a codebase in working memory (METR's 5-year veterans), prompting becomes *indirection*: translating thoughts from brain → English prompt → waiting for generation → reading foreign code → fixing subtle mismatches → running tests. Typing was never their bottleneck; prompt translation and review added overhead.
4. **Cognitive relief masquerading as speed.** This is the single most insidious trap in the METR data. Why did experienced developers walk away convinced they were **20% faster** when they were actually **19% slower**? Because *effort feels different from elapsed time*. Writing tricky boilerplate, scrolling docs, and managing syntax taxes working memory continuously. Watching an agent stream plausible code feels effortless, novel, and productive — much like reading a summary instead of wrestling with a problem yourself. Checking, waiting, nudging, and discarding bad attempts scatter time into 30-second micro-pauses that humans systematically undercount. Without a stopwatch and outcome metrics, teams mistake **lower cognitive friction** for **higher delivery speed**.

### Connecting the paradox to our Step 2 Waitlist run

Now look at our own controlled experiment in `examples/waitlist-app/` — documented in full inside `docs/telemetry/step2-vip-webhooks-run.md` — through the lens of those three studies.

On commit `f7c9ff1`, we handed an isolated coding agent (`feat/vip-priority-webhooks`) *zero implementation code* and strictly four sets of repository artefacts prepared during Part I and Part II:

- `examples/waitlist-app/AGENTS.md` (scope, eight non-negotiable invariants, repo map, exact verification commands)
- `docs/specs/vip-priority-and-webhooks.md` (UC-5, UC-6, NFR-5 through NFR-8, traceability matrix)
- `docs/adr/0003-webhook-delivery-and-ssrf-boundaries.md` (signing, SSRF rules, timeout isolation)
- `docs/diagrams/*.mmd` (`domain-class.mmd` and `c4-containers.mmd`)

Here is what the verified telemetry recorded:

- **Wall-clock time:** **3 min 21 s** from agent launch (`10:22:56+08:00`) to completion (`10:26:17+08:00`). *(Because the subagent runtime did not expose token counts, the log records exact wall time, diff size, and check outputs rather than guessing token totals.)*
- **Diff footprint:** **6 modified tracked files** (`+131 / -11` lines across `strategies.py`, `factory.py`, and both mirrored `.mmd` diagrams) plus **2 new files** (`webhook.py` at 199 agent lines, `test_vip_and_webhooks.py` at 604 agent lines — growing to **217** and **619** lines respectively, **836 lines** total, after the human security review fix).
- **Guarded files untouched:** `git diff` returned completely empty on `waitlist_service.py`, `tests/test_characterisation.py`, and `pyproject.toml` (zero new runtime dependencies).
- **Automated checks:**
  - `pytest`: grew from the **43 passed** baseline to **89 passed** on the agent's first test run (**+46 tests**), and **90 passed** (`2.28 s`) after the post-review redirect test.
  - `ruff check .`: caught **6 issues on pass 1** (one `SIM102` nested `if`, four `E501` line-length violations, one `I001` import order issue), all cleared on pass 2.
  - `mypy src tests`: caught **1 error on pass 1** (an unused `# type: ignore[attr-defined]`), cleared on pass 2 (`25` source files clean).
  - `python scripts/check_drift.py`: passed cleanly (`8` state enum members, `9` protocol methods, `10` `AGENTS.md` doc refs, `5` diagram mirrors).
- **Post-agent human review catches:**
  1. **Redirect-based SSRF bypass (NFR-5):** `_default_transport()` called `urllib.request.urlopen()`, which follows HTTP `301`/`302`/`303`/`307`/`308` redirects automatically — allowing a public HTTPS endpoint to redirect straight to `http://169.254.169.254/latest/meta-data/`. Adding `_NoRedirectHandler` and `test_no_redirect_handler_blocks_ssrf_redirects()` brought the suite to **90 passed**.
  2. **Self-reported arithmetic slip:** The agent's completion summary claimed *"52 new test cases"*, whereas `pytest` actually collected **89** tests against the **43** baseline (**+46**, not `+52`). Never treat agent prose summaries as ground truth; always verify directly against tool output.

Do **not** misread that 3 min 21 s number as a rebuttal to METR — it actually *confirms* the same underlying mechanism from the opposite side. Three honest caveats belong right beside the headline number:

1. **The clock excluded Part I prep.** `AGENTS.md`, ADRs, Mermaid diagrams, `PromotionStrategy` / `NotificationAdapter` protocols, `test_characterisation.py`, and `check_drift.py` were upfront investment. Without them, the agent would have hit the same tacit-context deficit seen in METR's study.
2. **One clean feature is not a benchmark.** A scoped adapter in a small Python service is far simpler than debugging a decade-old race condition in a mature compiler.
3. **Human review still mattered.** Even with 89 green tests in 3 minutes, a real security bug slipped past pass 1 *and* the agent misreported its own test count.

That is the real resolution to the productivity paradox. **AI does not act as a uniform multiplier on every task.** It multiplies the value of *explicit context* and *fast, deterministic feedback loops*, while penalising ambiguous specs, unrecorded conventions, and casual verification. Teams that skip Part I and chase Rung 4 magic end up living inside the METR slowdown while convincing themselves they are flying. Teams that encode boundaries into the repository, measure elapsed time honestly instead of trusting vibes, and keep human review sharp on security and contracts turn fast syntax into genuine engineering leverage.

> **Snapshot (2026-12): Current model and editor ergonomics.** Tooling across Rungs 1–5 evolves faster than engineering principles, so treat specific workflows here as a point-in-time snapshot rather than permanent doctrine:
> - **Repository-native agents vs. chat panes:** Most mainstream AI IDEs and CLI agents now run directly inside the repository loop — reading `AGENTS.md` (or thin vendor pointers), editing across multiple files, executing shell tests, and iterating on `ruff`/`mypy`/`pytest` failures before returning control.
> - **Longer context is not better context:** Even with large context windows, dumping an entire repo or sprawling chat history into a turn degrades precision, inflates cost, and increases rule dilution. Targeted progressive disclosure (`AGENTS.md` pointing to feature specs, relevant ADRs, and `.mmd` diagrams) consistently beats giant prompts.
> - **Interactive approvals and sandboxes:** Current tools mix auto-run allow-lists with explicit permission prompts for network access, package installs, and destructive shell commands. Treat default sandbox settings as a baseline, not a substitute for least-privilege CI and secret isolation (covered in Chapter 11).
> - **Model choice is now routing, not loyalty:** Practitioners routinely pair fast, lower-cost models for Rung 1–2 boilerplate and mechanical edits with stronger reasoning models for Rung 4 architectural planning, tricky debugging, and security review. Keep your engineering contracts model-agnostic so swapping providers next quarter requires changing a config flag rather than rewriting your workflow.

---

## 10.5 Try This

Set aside 15–20 minutes on your own repository this week to replace intuition with evidence:

1. **Time one real task with vs. without AI.** Pick two comparable small maintenance tickets (for example, adding validation plus tests to similar endpoints). Start a real stopwatch — including prompting, waiting, diff review, lint/type fixes, and rework. Record your predicted speedup *before* starting, then compare it to actual elapsed minutes afterward.
2. **Classify your team's repos on the vibe-vs-agentic matrix.** Tag every repo or script folder touched in the last 30 days as **Discovery (vibe lane)** or **Production (agentic lane)** using the four tripwires in §10.2. Flag anything that drifted into Production without `AGENTS.md`, CI gates, or tests, and decide whether to retire, quarantine, or promote it cleanly.
3. **Audit one PR's rung.** On your next review, note which rung (1–5) produced the diff and check whether your repo's context and CI matched that rung's failure mode. If a Rung 4 agent ran without a spec, type checker, or characterisation tests, name the single missing artefact that would halve the next review.
4. **Time-box a disposable spike.** Next time someone asks "how hard is X?", spend 20 minutes on a scratch branch or `spikes/` folder using synthetic data only. Write five lines of findings (constraints, edge cases, chosen seam or dependency), **delete the spike code**, and implement the real change inside the repo's contracts — or log why you skipped it.

Understanding where AI genuinely accelerates work — and where it quietly slows down experienced teams — puts the operating model on solid ground. Next, in Chapter 11, we zoom inside **the harness and the factory model**: how to wrap coding agents in rules, sandboxes, hooks, agent-proof test suites, and evaluator loops so autonomy stays safe, observable, and honest at scale.
