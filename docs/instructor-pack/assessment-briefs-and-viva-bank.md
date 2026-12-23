# Assessment Briefs, Shared Rubric, AI Policy & Viva Question Bank

Operational teaching kit shared across all three jurisdiction specifications (**MQA Table 4**, **UK FHEQ Level 6**, and **ABET CAC/EAC**).

**Unified Assessment Split:** **70% Continuous** (`A1: 20%`, `A2: 20%`, `A3: 30%`) / **30% Final** (`A4a Live Viva: 10%`, `A4b Scenario Exam: 20%`).

---

## 1. Tiered Generative AI Academic Integrity Policy

| Tier | Applies To | Rule | Documentation Required |
|---|---|---|---|
| **Tier 1 — Unassisted** | **A4a** Live Viva & **A4b** Closed-Book Exam | **Zero AI tools permitted.** Invigilated individual verification of comprehension. | Standard exam attendance / oral recording (where permitted by policy) |
| **Tier 2 — Governed & Logged** | **A2** Agentic Lab, **A3** Capstone *(and optional in A1)* | Coding agents are permitted **only** inside a documented harness with committed `AGENTS.md`, specs, unmodified protected tests, and verifiable logs. | Honest telemetry log (`git diff --stat`, raw `pytest`/`ruff`/`mypy` output, wall-clock time; never guess token counts) |
| **Tier 3 — Misconduct Triggers** | All assessments | (1) Fabricating test counts, coverage, or token telemetry; (2) weakening, skipping, or deleting protected/characterisation tests to fake green CI; (3) submitting code you cannot explain during the live A4a viva. | Referred under institutional Academic Integrity regulations |

---

## 2. Student Assessment Briefs

### A1. Part I Artefact Portfolio — 20% *(Individual · MQA/ABET Wk 8 · UK Wk 7)*
**CLOs / ILOs:** CLO 1, CLO 2 · **AI Policy:** Tier 2 *(optional, disclosed)*

Build a self-contained service (or extend an instructor-assigned domain comparable to *Event Sign-up & Waitlist Service*) demonstrating every Part I SDLC artefact:

- **Spec & NFRs (`docs/specs/`):** At least 3 use cases, MoSCoW priorities, 4 measurable NFRs (latency, idempotency, auditability, authorisation/SSRF), and a traceability matrix to tests.
- **Diagrams & ADRs (`docs/diagrams/`, `docs/adr/`):** `context.mmd`, `c4-containers.mmd`, `domain-class.mmd`, one state diagram, one sequence diagram covering a race/retry path, and 2 lightweight ADRs.
- **Implementation & Verification (`src/`, `tests/`):** At least two `typing.Protocol` seams with two swappable implementations (e.g., `InMemory` + `SQLite`), parametrised contract test suite, one characterisation test, and green `ruff`, strict `mypy`, `pytest`, and drift checks.
- **Submission:** Git repository URL + tagged commit `part1-baseline` + 1-page reflection comparing process choice (Waterfall / V-Model / Agile) for your domain.

### A2. Controlled Agentic Lab & Security Audit — 20% *(Individual · MQA/ABET Wk 11 · UK Wk 10)*
**CLOs / ILOs:** CLO 3, CLO 4 · **AI Policy:** Tier 2 *(governed & logged)*

Mirrors *Step 2* of the textbook (**Appendix A**). Starting from a clean base commit (`ch08` or your A1 baseline) with **zero pre-written implementation code**:

1. Distil `AGENTS.md` (≤ 150 lines) from your Part I artefacts + a scoped feature spec (e.g., priority promotion + outbound webhook notifications).
2. Execute a coding agent inside an isolated branch/Git worktree under bounded retries (max 3 attempts per gate).
3. Perform an **independent security & quality audit** of the resulting diff against real client defaults (e.g., HTTP redirects, DNS/IPv6 SSRF, timeout bounds, secret leakage in logs) and run **at least 3 manual mutation perturbations**.
4. **Submission:** Raw PR diff, proof that protected files (`tests/test_characterisation.py`, `pyproject.toml`) show empty `git diff`, honest telemetry log (exact command outputs & wall-clock time; unavailable metrics marked `unavailable`), and a 600-word audit report.

*Zero-API-Cost Alternative:* Complete steps 3–4 as an independent evaluator on two instructor-supplied anonymised agent PR diffs (including one planted redirect/SSRF flaw and one overstated prose test count).

### A3. Team Capstone ("Built Twice") & Post-Mortem — 30% *(Team of 3–4 · MQA/ABET Wk 14 · UK Wk 12)*
**CLOs / ILOs:** CLO 1–4 · **AI Policy:** Tier 2 *(governed & logged)*

Deliver a deployed web service built across two tagged stages:

- **Tag `v1-human`:** Core baseline service with full Part I artefacts, automated CI, and working deployment.
- **Tag `v2-agentic`:** Substantial feature extension built via governed agentic PR loop, peer-reviewed using the **Appendix B.5** Human + AI-Assisted PR Checklist.
- **Post-Mortem (2,000 words):** Side-by-side human-vs-agent diff footprint, real failure modes caught (and what caught them), anti-Goodhart metric selection (at least one speed metric paired with one stability/quality ballast metric), and a 30-day team adoption recommendation.

**Individual Grade Modifier (±15%):**
Each student's individual A3 mark is computed as:

$$\text{A3}_{\text{individual}} = \min\!\left(100,\; \max\!\left(0,\; \text{A3}_{\text{team}} + \Delta_{\text{peer+git}}\right)\right)$$

where $\Delta_{\text{peer+git}} \in [-15, +15]$ combines anonymised peer contribution ratings (mean `1–5` scale) and verifiable Git evidence (authored commits, substantive PR review comments, resolved issues). Adjustments beyond ±5 points require documented moderator sign-off.

### A4a. Unassisted Live Code-Walkthrough Viva — 10% *(Individual · 20 min · Tier 1)*
**CLOs / ILOs:** CLO 2, CLO 4 · **Hurdle Component**

No laptops with AI assistants, notes, or web search. The examiner opens **two randomly selected PRs/diffs** from the student's A1–A3 repositories and asks 3–4 questions from the Viva Question Bank below (5 minutes per question + follow-up probes). Tests genuine comprehension and catches unexamined AI-generated code.

### A4b. Closed-Book Scenario Examination — 20% *(Individual · 90 min · Tier 1)*
**CLOs / ILOs:** CLO 1, CLO 4 · **Hurdle Component**

Four structured scenario questions (25 marks each, 100 total):
1. **Requirements, State & Concurrency (Ch 3, 5):** Draft an NFR + state transition fix for a double-booking/idempotency race.
2. **Architecture, Seams & Trade-Offs (Ch 4, 6, 8):** Design a swappable adapter boundary and ADR for an ephemeral serverless runtime.
3. **Security & Agentic Governance (Ch 7, 11):** Audit an outbound webhook/MCP snippet for OWASP `LLM01`, `ASI01–02`, `ASI06`, SSRF, and redirect defaults; propose an agent-proof test.
4. **Empirical Evidence, Metrics & Ethics (Ch 1, 10, 13):** Reconcile conflicting productivity findings (Peng 2023 vs. METR 2025 vs. DORA 2024/2025), identify a Goodhart trap, and apply a defence-in-depth lesson from Therac-25.

---

## 3. Shared 4-Band Analytic Rubric

*(Mapped seamlessly to MQA/US Letter Grades, UK Honours Bands, and ABET Criterion 4 PI Levels.)*

| Criterion *(Weight)* | Exemplary / First / `A` / `PI=4` *(80–100% · UK 70%+)* | Proficient / 2:1 / `B` / `PI=3` *(65–79% · UK 60–69%)* | Developing / 2:2–3rd / `C` / `PI=2` *(50–64% · UK 40–59%)* | Unsatisfactory / Fail / `F` / `PI=1` *(<50% · UK <40%)* |
|---|---|---|---|---|
| **Specs, Models & Architecture** *(CLO 1 · 25%)* | Ambiguity-free use cases & measurable NFRs; `.mmd` diagrams match code 1:1 (`0` drift); ADRs weigh concrete trade-offs. | Clear specs, NFRs, and `.mmd` views with minor gaps; ADRs justify key choices. | Basic specs & diagrams present; noticeable drift or vague/untestable NFRs. | Missing/contradictory specs or diagrams disconnected from code. |
| **Implementation & Verification** *(CLO 2 · 25%)* | Clean `Protocol` seams, zero `ruff`/`mypy` warnings, boundary + contract + characterisation tests, green CI/deploy. | Modular code passing static checks and core tests; minor edge-case omissions. | Functional baseline with basic unit tests; leaky boundaries or brittle tests. | Broken build, bypassed checks, or failing/missing automated tests. |
| **Agentic Harness & Security** *(CLO 3 · 25%)* | Tight `AGENTS.md` (≤150 lines), bounded retries, protected tests intact, real client defaults tested, honest verified telemetry. | Sound harness and security checks; minor context bloat or incomplete log details. | Basic agent guidance; misses subtle library default or logs loosely. | Unbounded "vibe coding", tampered tests, fabricated counts, or secret/SSRF flaw. |
| **Comprehension, Evidence & Ethics** *(CLO 4 · 25%)* | Explains every line of own diffs live; reconciles primary studies rigorously; rigorous safety/governance analysis. | Explains main paths accurately; cites primary studies appropriately. | High-level explanation only; hesitation on edge cases or empirical nuance. | Cannot explain submitted code live (comprehension debt) or breaches AI policy. |

---

## 4. Unassisted Live Viva Question Bank (15 Questions)

*Instructors select 3–4 questions per student, always anchoring at least one directly to a file in that student's own A1–A3 Git history. Rotate 5+ questions annually.*

### CLO 1 — Specifications, Diagrams & Architecture
1. **Idempotency ordering:** In `UC-2`, why must `Idempotency-Key` replay be checked *before* duplicate-`email` rejection? What HTTP status breaks if those two checks are swapped?
   - *Pass criteria:* Legitimate retries return the original registration (`200`) rather than failing with `409 Conflict` and risking duplicate client retries or inconsistent UI.
2. **Making illegal states unrepresentable:** Point to one transition your state diagram rejects. Show the exact line of Python enforcing it — or identify the gap if code permits it.
   - *Pass criteria:* Maps diagram edge directly to domain validation / `Enum` guard (e.g., cannot open a `CANCELLED` event or double-cancel a registration).
3. **Ephemeral serverless persistence:** Why can this service not simply persist its SQLite file inside Vercel's working directory in production? Which ADR and pattern mitigate that constraint?
   - *Pass criteria:* Serverless filesystems are ephemeral/stateless; ADR-0001 isolates persistence behind `EventRepository` (`Protocol`) so production swaps in managed Postgres via `DATABASE_URL` without editing domain logic.
4. **NFR testability:** Pick one NFR from your spec. Could a coding agent pass it while violating the user's real expectation? How would you tighten its wording?
   - *Pass criteria:* Replaces vague adjectives ("fast", "secure") with falsifiable thresholds and test bindings (e.g., warm p95 latency excluding external webhooks, `::ffff:127.0.0.1` blocked).

### CLO 2 — Implementation, Patterns & Verification
5. **`Protocol` seam justification:** Why use `typing.Protocol` (structural typing) instead of importing a concrete database SDK directly inside `WaitlistService`? Name the real cost of that abstraction.
   - *Pass criteria:* Swappable adapters, fast offline contract tests, zero vendor leakage; honest trade-off is extra boilerplate/indirection justified only when volatility or testability demands it.
6. **Parametrised contract tests:** If you add a `PostgresEventRepository`, why is running the *same* `test_repository_contract.py` fixture stronger than writing separate Postgres-only unit tests?
   - *Pass criteria:* Eliminates shared-blind-spot drift on `NULL` ordering, email case-folding, and monotonic FIFO sequence numbers across backends.
7. **Characterisation tests vs. unit tests:** How does `tests/test_characterisation.py` differ from a feature unit test, and why must it remain off-limits during routine agent refactors?
   - *Pass criteria:* Locks existing observable v1 contract/API behaviour before refactoring; editing it lets an agent chase green CI by changing expectations rather than fixing regressions.
8. **Mutation sanity check:** If I flip `<=` to `<` on your last-seat capacity check (or `timeout_seconds <= 0` to `< 0`), which exact test turns red and why?
   - *Pass criteria:* Identifies specific boundary test and explains why line coverage alone never proves assertion strength.

### CLO 3 — Harnesses, Drift & Agentic Security
9. **Drift guard mechanics:** Explain what `scripts/check_drift.py` parses with Python's `ast` module and name one kind of drift it *still* cannot catch automatically.
   - *Pass criteria:* Checks `Enum` members vs. `waitlist-state.mmd`, `Protocol` methods vs. `domain-class.mmd`, `AGENTS.md` doc paths, and mirror parity; does *not* catch semantic prose contradictions or runtime concurrency bugs.
10. **Redirect-based SSRF bypass:** Your `validate_webhook_url()` rejects `http://169.254.169.254/` and passes 100% of unit tests. How can an attacker still hit that metadata IP via `urllib.request.urlopen()`, and why did fake-transport tests miss it?
    - *Pass criteria:* `urlopen()` follows HTTP `301`/`302`/`303`/`307`/`308` redirects by default; fake/mocked transports never execute real handler policy. Fix uses `_NoRedirectHandler` tested directly without mocking.
11. **Progressive disclosure vs. bloat:** Why keep `AGENTS.md` under ~150 lines instead of pasting your full wiki and coding style guide inside it? Where should formatting and type rules live instead?
    - *Pass criteria:* Long instructions dilute context attention and burn tokens; push deterministic rules into `ruff`, `mypy`, `pytest`, and AST checks.
12. **OWASP `ASI01` & `ASI06`:** Explain the difference between *Agent Goal Hijack* (`ASI01`) and *Memory/Context Poisoning* (`ASI06`) in a GitHub PR workflow. Give one harness control for each.
    - *Pass criteria:* `ASI01` hijacks one session via untrusted issue/PR text (control: read-only triage, control/data separation); `ASI06` persists malicious instructions into `AGENTS.md`/memory across future sessions (control: human PR review, block auto-writes).

### CLO 4 — Empirical Evidence, Economics & Ethics
13. **Reconciling the productivity paradox:** Peng et al. (2023) measured **55.8% faster**, while METR (2025) measured **19% slower** (despite developers predicting 24% faster). Are those studies contradicting each other?
    - *Pass criteria:* No — greenfield isolated HTTP server (Peng) vs. experienced maintainers working on complex familiar repositories (METR); also explains perception-vs-reality bias and DORA's "amplifier" finding.
14. **Goodhart's Law in engineering teams:** A VP sets a KPI of *"lines of agent-generated code merged per sprint"*. Predict two failure modes and propose one ballast metric to counteract them.
    - *Pass criteria:* Predicts bloat/churn/duplicated code (cf. GitClear 2025), rubber-stamped PRs, rising incident rates; pairs delivery throughput with stability/change-failure rate, rework, or defect escape rate.
15. **Therac-25 & automation bias:** What lesson connects the Therac-25 radiation accidents (Leveson & Turner, 1993) to an engineer merging a polished agent PR in 90 seconds because CI is green (`ASI09`)?
    - *Pass criteria:* Misplaced trust in software/automation without independent defence-in-depth checks and human understanding turns latent race/boundary faults into catastrophic failures.
