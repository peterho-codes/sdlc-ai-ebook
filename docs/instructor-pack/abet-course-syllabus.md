# ABET Course Syllabus & Criterion 4 CQI Plan

*Formatted directly to the **ABET Self-Study Report (Appendix A) Course Syllabus** template, mapped to both **CAC (Computing Accreditation Commission)** and **EAC (Engineering Accreditation Commission)** Student Outcomes.*

---

## ABET Appendix A — Official Course Syllabus

### 1. Course Number and Name
**`CS 410` / `SE 410` — Software Engineering in the Agentic Era**

### 2. Credits and Contact Hours
**3 semester credit hours** · 2 hours lecture + 2 hours supervised studio/lab per week across 14 teaching weeks plus Finals Week *(~135–150 total student effort hours).*

### 3. Instructor's or Course Coordinator's Name
*[To be completed by department — Course Coordinator]*

### 4. Textbook, Title, Author, and Year
- **Required (OER, DRM-free, zero cost):** Ho, P. (`@peterho-codes`). *From Blueprints to Agents — The SDLC You Know, and the One That's Here* (`v1.3.0`, 2026), adapted from `open-swe-book` (`1.0b16`, commit `a16935d`, © 2026 Thomas Hastings). CC BY-SA 4.0. https://github.com/peterho-codes/sdlc-ai-ebook · https://peterho-codes.github.io/sdlc-ai-ebook/
- **Supplemental Materials:**
  - Companion repository: `examples/waitlist-app/` (Python 3.12+, `uv`, FastAPI, `ruff`, `mypy`, `pytest`; MIT Licence; tags `ch03`–`ch09`).
  - Selected primary studies from textbook **Appendix C** (Brooks 1987; Leveson & Turner 1993; Yang et al. 2024; Becker et al. / METR 2025; DORA 2024/2025; Pearce et al. 2022; Perry et al. 2023; OWASP Top 10 for LLM & Agentic Applications).

### 5. Specific Course Information
- **Brief description of the content of the course (catalogue description):** Principles and practices of modern software engineering spanning traditional lifecycle artefacts (requirements, NFRs, C4/UML Mermaid modelling, ADRs, design patterns, static analysis, automated contract and characterisation testing, application security baselines, CI/CD) and their reuse inside governed agentic engineering harnesses (`AGENTS.md`, drift checks, bounded verification loops, Least Agency security, outcome metrics). Students deliver and defend a production-deployed service built both manually and with coding agents.
- **Prerequisites or co-requisites:** Data Structures & Algorithms, Object-Oriented Programming (Python or equivalent typed OO language), version control (Git), and introductory HTTP/web systems.
- **Required, elective, or selected elective:** Required core course for BS Software Engineering / Selected upper-division elective for BS Computer Science *(adapt to institutional degree sheet)*.

### 6. Specific Goals for the Course

#### (a) Specific Outcomes of Instruction (Course Learning Outcomes)
Upon completion of this course, students will be able to:

1. **CLO 1:** Formulate verifiable software specifications, measurable NFRs, C4/UML Mermaid diagrams, and lightweight ADRs for a real-world web service.
2. **CLO 2:** Implement modular, testable services using interface seams (`Protocol`, Repository, Strategy, Observer, Adapter, Factory), static checks, automated contract/characterisation tests, and CI/CD pipelines.
3. **CLO 3:** Design and govern an agentic engineering harness (`AGENTS.md`, AST drift guards, bounded loops, agent-proof test suites, Least Agency controls) to deliver features safely with coding agents.
4. **CLO 4:** Evaluate primary empirical evidence, security failure modes (OWASP LLM/Agentic, SSRF, unsafe client defaults), professional ethics, and outcome metrics to defend engineering trade-offs orally and in writing without comprehension debt.

#### (b) Mapping to ABET Student Outcomes

**Key:** **P** = Primary *(directly assessed with embedded rubric)* · **R** = Reinforcing

##### ABET CAC Student Outcomes (Computer Science, 1–6)

| CLO | CAC SO1 *(Analyse complex computing problem)* | CAC SO2 *(Design, implement & evaluate solution)* | CAC SO3 *(Communicate effectively)* | CAC SO4 *(Professional, legal & ethical judgements)* | CAC SO5 *(Function effectively on a team)* | CAC SO6 *(Apply CS theory & SW dev fundamentals)* |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **CLO 1** | **P** | **P** | R | — | — | R |
| **CLO 2** | — | **P** | — | — | R | **P** |
| **CLO 3** | R | **P** | R | **P** | R | **P** |
| **CLO 4** | R | — | **P** | **P** | **P** | — |

##### ABET EAC Student Outcomes (Engineering / Software Engineering, 1–7)

| CLO | EAC SO1 *(Solve complex eng. problems)* | EAC SO2 *(Eng. design w/ constraints)* | EAC SO3 *(Communicate effectively)* | EAC SO4 *(Ethical & professional resp.)* | EAC SO5 *(Teamwork & leadership)* | EAC SO6 *(Experimentation & data analysis)* | EAC SO7 *(Acquire & apply new knowledge)* |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **CLO 1** | **P** | **P** | R | — | — | — | — |
| **CLO 2** | **P** | **P** | — | — | R | R | — |
| **CLO 3** | R | **P** | R | **P** | R | **P** | **P** |
| **CLO 4** | — | — | **P** | **P** | **P** | **P** | **P** |

*(Note: `EAC SO6` is satisfied through A2's controlled agentic experiment, mutation checks, and empirical reconciliation of METR/DORA data; `EAC SO7` through evaluating fast-moving agentic tooling via dated `Snapshot` sidebars and primary literature.)*

### 7. Brief List of Topics to Be Covered (14 Teaching Weeks + Finals)

1. Why software engineering: essential vs. accidental complexity, Iron Triangle, Therac-25 safety ethics *(Ch 1)*
2. Process models: Waterfall, V-Model, Agile/Scrum, cost-of-change curve, TDD *(Ch 2)*
3. Requirements engineering: user stories, INVEST, MoSCoW, use cases, measurable NFRs *(Ch 3; tag `ch03`)*
4. System context, block diagrams, C4 Levels 1–2 in Mermaid, 4+1 views, lightweight ADRs *(Ch 4; tag `ch04`)*
5. Living UML in Mermaid: class, state (invalid-state prevention), and sequence race diagrams *(Ch 5; tag `ch05`)*
6. Architectural & GoF patterns in Python using `typing.Protocol` (Repository, Strategy, Observer, Adapter, Factory) *(Ch 6; tag `ch06`)*
7. Quality assurance: code reviews, `ruff`/`mypy`, contract/property tests, OWASP & SSRF security baseline *(Ch 7; tag `ch07`)*
8. Version control, atomic PRs, GitHub Actions CI/CD, serverless persistence trade-offs, characterisation tests *(Ch 8; tag `ch08`)*
9. Diagrams, specs, and ADRs as agent context: `AGENTS.md`, progressive disclosure, AST drift prevention *(Ch 9; tag `ch09`)*
10. Vibe coding vs. agentic engineering; empirical productivity paradox (Peng 2023, Cui 2024/2026, METR 2025, DORA 2024/2025) *(Ch 10)*
11. Five-layer agent harness (`Agent = Model + Harness`), Git worktrees, bounded loops, generator/evaluator split *(Ch 11)*
12. Agent-proof test suites, mutation checks, and Least Agency security (`LLM01–10`, `ASI01–09`, secret & egress isolation) *(Ch 11)*
13. Five operational SDLC loops, the 80% problem, AI-assisted PR review checklist *(Ch 12)*
14. Outcome Engineering (anti-Goodhart metrics), CapEx/OpEx economics, 30-day team adoption, "Built Twice" capstone post-mortem *(Ch 13; App A)*
15. **Finals Week:** Unassisted live code-walkthrough viva (`A4a`) & closed-book scenario examination (`A4b`).

---

## ABET Criterion 4 — Continuous Improvement Assessment Plan

### Grading Structure (100% — 70% Continuous / 30% Final)

| Assessment | Weight | Direct Measure For | Format |
|---|---:|---|---|
| **A1.** Part I Artefact Portfolio | 20% | CLO 1, CLO 2 | Individual repo (Week 8) |
| **A2.** Controlled Agentic Lab & Security Audit | 20% | CLO 3, CLO 4 | Individual branch, telemetry & audit (Week 11) |
| **A3.** Team Capstone ("Built Twice") + Post-Mortem | 30% | CLO 1–4 | Team of 3–4 w/ ±15% indiv. modifier (Week 14) |
| **A4a.** Unassisted Live Code-Walkthrough Viva | 10% | CLO 2, CLO 4 | Individual, 20 min, no AI (Finals) |
| **A4b.** Closed-Book Scenario Examination | 20% | CLO 1, CLO 4 | Individual, 90 min, no AI (Finals) |

### Performance Indicators (PIs) & 4-Level Attainment Scale

- **Scale:** `4` Exemplary · `3` Proficient *(meets standard)* · `2` Developing · `1` Unsatisfactory.
- **Department Benchmark (Direct Target):** **≥ 75%** of students achieve **`3` (Proficient) or higher** on every PI.
- **Indirect Measure:** End-of-term anonymous student CLO confidence survey (5-point Likert; target mean ≥ `3.8 / 5.0`) + annual industry advisory board review of A3 sample repositories.

| PI ID | Mapped Outcome(s) | Performance Indicator | Primary Instrument |
|---|---|---|---|
| **PI-1** | CAC SO1, SO2 · EAC SO1, SO2 | Produces unambiguous specs, measurable NFRs, and `.mmd` models with `0` AST drift (`check_drift.py`). | A1, A3 |
| **PI-2** | CAC SO2, SO6 · EAC SO1, SO2 | Implements decoupled `Protocol` seams passing `ruff`, strict `mypy`, contract tests, and CI. | A1, A3, A4a |
| **PI-3** | CAC SO2, SO4, SO6 · EAC SO2, SO6, SO7 | Governs coding agents via tight `AGENTS.md`, bounded retries, unmodified protected tests, and verified telemetry. | A2, A3 |
| **PI-4** | CAC SO3, SO4, SO5 · EAC SO3, SO4, SO5, SO6 | Detects real client-default/OWASP risks, explains own diffs live unassisted, and evaluates primary empirical data honestly. | A2, A3, A4a, A4b |

### Closing-the-Loop CQI Record Template

| Academic Term | PI Below 75%? | Root Cause Observed | Concrete Corrective Action | Re-Assessment Term & Result |
|---|---|---|---|---|
| *[e.g., Fall 2027]* | *[PI-3: 68%]* | *[Students mocked `urlopen` without testing `_NoRedirectHandler`]* | *[Add 20-min live Week 7 security-review demo of real HTTP defaults]* | *[Spring 2028: target ≥ 75%]* |

---

*See [`assessment-briefs-and-viva-bank.md`](assessment-briefs-and-viva-bank.md) for ready-to-distribute student briefs, the shared rubric, the 3-tier AI policy, and the 15-question unassisted viva bank.*
