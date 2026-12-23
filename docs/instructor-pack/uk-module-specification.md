# UK Higher Education Module Specification

*Aligned to the UK Quality Code, Framework for Higher Education Qualifications (**FHEQ Level 6** / **SCQF Level 10**), **QAA Subject Benchmark Statement: Computing (2022)**, and **BCS (The Chartered Institute for IT)** CITP/CEng accreditation themes.*

---

## 1. Module Summary

| Field | Detail |
|---|---|
| **Module Title** | Software Engineering in the Agentic Era |
| **Module Code** | `COMP3040` *(placeholder for institutional registry)* |
| **Academic Level** | **FHEQ Level 6** (Final-Year BSc Hons / BEng Hons) · **SCQF Level 10** |
| **Credit Value** | **15 UK CATS Credits** (**7.5 ECTS**) · *See scaling box below for 20 CATS / 200h* |
| **Total Student Study Hours** | **150.0 Hours** (`51.0h` scheduled + `99.0h` guided independent study) |
| **Delivery Period** | 12 teaching weeks + Assessment Period (Single Semester) |
| **Prerequisites** | Level 5 Software Development / OOP (Python or equivalent typed OO language), Data Structures, Git fundamentals, and basic HTTP/web concepts |
| **Module Leader** | *[To be completed by academic department]* |
| **Core Text (OER)** | *From Blueprints to Agents — The SDLC You Know, and the One That's Here* (`v1.1.1`, Peter Ho `@peterho-codes`, DRM-free CC BY-SA 4.0 · https://peterho-codes.github.io/sdlc-ai-ebook/) |
| **Companion Repository** | `examples/waitlist-app/` (MIT Licence; milestone tags `ch03`–`ch09`) |

> **Scaling to 20 UK CATS (200 Hours / 10 ECTS):** Add **24h** scheduled seminar/surgery support (Weeks 1–12, `+2h/wk` tutorial clinic) and **26h** independent empirical critique & extended capstone testing/deployment work (keeping the identical 70% / 30% assessment split).

---

## 2. Module Aims & Overview

This module develops rigorous software engineering judgement suitable for modern teams deploying AI coding agents. Students first establish durable lifecycle artefacts — requirements and measurable non-functional requirements (NFRs), C4/UML architecture models in plain-text Mermaid, lightweight Architecture Decision Records (ADRs), Python `Protocol` design patterns, automated contract tests, application security baselines, CI/CD, and characterisation tests — before converting those exact artefacts into enforceable agent harnesses, bounded verification loops, and Least Agency security controls. Assessment combines governed collaborative delivery with unassisted live verification to guarantee individual mastery and eliminate comprehension debt.

---

## 3. Intended Learning Outcomes (ILOs)

Mapped to the **QAA Computing Subject Benchmark Statement (2022)** and **BCS** professional standards:

| ILO | Category | On successful completion of this module, students will be able to: | QAA Computing (2022) / BCS Theme |
|---|---|---|---|
| **ILO 1** | **Intellectual / Cognitive** | Formulate unambiguous specifications, measurable NFRs, C4/UML Mermaid diagrams, and lightweight ADRs, justifying structural trade-offs against stakeholder and operational constraints. | Requirements analysis, architecture & design; BCS *System Design* |
| **ILO 2** | **Practical / Subject-Specific** | Implement modular, maintainable software services using interface seams (`Protocol`, Repository, Strategy, Observer, Adapter, Factory), static checks, automated contract/characterisation tests, and CI/CD pipelines. | Software engineering lifecycle, testing & deployment; BCS *Implementation & Verification* |
| **ILO 3** | **Practical / Professional** | Design, operate, and audit an agentic engineering harness (`AGENTS.md`, AST drift checks, bounded retry loops, agent-proof test suites, Least Agency sandboxing) to ship features safely with coding agents. | Emerging technologies, AI governance & secure engineering; BCS *Cyber Security & Resilience* |
| **ILO 4** | **Knowledge & Transferable** | Critically evaluate primary empirical studies, OWASP LLM/Agentic threat models, safety ethics (e.g., Therac-25), and team outcome metrics, defending their own diffs orally and in writing without AI assistance. | Ethics, EDI, professional responsibility, communication & teamwork; BCS *Professionalism* |

---

## 4. Indicative 12-Week Syllabus

| Week | Topic & Reading | Studio / Lab Activity *(Companion Tag)* | ILOs |
|---:|---|---|---|
| **1** | Foundations, Ethics & Process Selection *(Ch 1–2)* | Setup `uv`/`ruff`/`mypy`/`pytest`; Therac-25 safety analysis; process-selection memo & TDD kata | ILO 1, 2, 4 |
| **2** | Requirements, Stories, MoSCoW & NFRs *(Ch 3; App B.4)* | Author use-case spec + NFR traceability matrix; inspect tag `ch03` | ILO 1 |
| **3** | System Context, C4 Levels 1–2 & ADRs *(Ch 4; App B.2–B.3)* | Produce `context.mmd`, `c4-containers.mmd`, and 2 lightweight ADRs; tag `ch04` | ILO 1 |
| **4** | Living UML in Mermaid *(Ch 5)* | Class, state, and sequence diagrams targeting race conditions; tag `ch05` | ILO 1 |
| **5** | Python Design Patterns & `Protocol` Seams *(Ch 6)* | Implement swappable Repository, Strategy, Observer, Adapter & Factory seams; tag `ch06` | ILO 2 |
| **6** | Quality, Contract Tests & AppSec Baseline *(Ch 7)* | Boundary/equivalence tests, contract suite, OWASP & SSRF redirect review; tag `ch07` | ILO 2, 4 |
| **7** | Git, CI/CD, Serverless Persistence & Characterisation *(Ch 8)* | Atomic PR flow, GitHub Actions, characterisation test; **Submit A1** *(tag `ch08`)* | ILO 1, 2 |
| **8** | The Bridge: Diagrams & ADRs as Agent Context *(Ch 9; App B.1)* | Distil Part I artefacts into `AGENTS.md` + AST drift check (`check_drift.py`); tag `ch09` | ILO 1, 3 |
| **9** | Vibe Coding vs. Agentic Engineering *(Ch 10; App C)* | Seminar critique of METR (2025), DORA (2024/2025), Peng et al. (2023); launch **A2** | ILO 3, 4 |
| **10** | Five-Layer Harness, Factory Loop & Least Agency *(Ch 11)* | Git worktrees, mutation check, protected-file guard; **Submit A2** | ILO 3, 4 |
| **11** | Five Operational SDLC Loops & AI-Assisted Review *(Ch 12; App B.5)* | Capstone Sprint 1: team baseline + PR review using checklist | ILO 2, 3 |
| **12** | Economics, Metrics, Adoption & Built-Twice Defence *(Ch 13; App A)* | Capstone Sprint 2: agentic extension, telemetry & post-mortem; **Submit A3** | ILO 1–4 |
| **AP** | **Assessment Period** | **Sit A4a (20-min Live Viva) & A4b (90-min Closed-Book Scenario Exam)** | ILO 1, 2, 4 |

---

## 5. Teaching & Learning Hours Breakdown (150.0 Hours)

| Category | Breakdown | Hours | Share |
|---|---|---:|---:|
| **Scheduled — Lectures / Seminars** | 12 weeks × 2.0 hrs | 24.0 | 16.0% |
| **Scheduled — Supervised Lab Studios** | 12 weeks × 2.0 hrs | 24.0 | 16.0% |
| **Scheduled — Summative Assessment** | A3 demo/check-in (`1.0h`) + A4a Viva (`0.5h`) + A4b Exam (`1.5h`) | 3.0 | 2.0% |
| **Subtotal — Scheduled Learning & Teaching** | | **51.0** | **34.0%** |
| **Independent — Directed Reading & Lab Prep** | 12 weeks × 4.0 hrs *(Ch 1–13, Appendices A–C, lab milestones)* | 48.0 | 32.0% |
| **Independent — Coursework Preparation** | A1 (`12.0h`) + A2 (`12.0h`) + A3 team build & post-mortem (`19.0h`) | 43.0 | 28.7% |
| **Independent — Exam & Viva Revision** | A4a viva prep (`3.0h`) + A4b scenario exam prep (`5.0h`) | 8.0 | 5.3% |
| **Subtotal — Guided Independent Study** | | **99.0** | **66.0%** |
| **Grand Total Study Hours** | **15 UK CATS / 7.5 ECTS** | **150.0** | **100.0%** |

---

## 6. Assessment Strategy, Honours Classification & Reassessment (Resit)

### Summative Assessment Summary (70% Coursework / 30% Invigilated)

| Code | Component | Weight | Submission | ILOs | Type & AI Policy Tier |
|---|---|---:|---|---|---|
| **A1** | Part I Artefact Portfolio | 20% | Week 7 *(Individual)* | ILO 1, 2 | Coursework *(Tier 2 — optional disclosed AI)* |
| **A2** | Controlled Agentic Lab & Security Audit | 20% | Week 10 *(Individual)* | ILO 3, 4 | Coursework *(Tier 2 — governed & logged)* |
| **A3** | Team Capstone ("Built Twice") + Post-Mortem | 30% | Week 12 *(Team; ±15% indiv. modifier)* | ILO 1–4 | Coursework *(Tier 2 — governed & logged)* |
| **A4a** | Live Code-Walkthrough Viva *(20 min)* | 10% | Assessment Period *(Individual)* | ILO 2, 4 | Oral Exam *(Tier 1 — unassisted)* |
| **A4b** | Closed-Book Scenario Examination *(90 min)* | 20% | Assessment Period *(Individual)* | ILO 1, 4 | Written Exam *(Tier 1 — unassisted)* |

- **Pass Mark & Threshold:** Overall module pass mark is **40%** (UK Honours standard). Students must achieve **≥ 40% across A4 (`A4a + A4b`)** as a minimum non-compensatable threshold verifying individual comprehension.
- **Honours Degree Classification Bands:**
  - **First Class (70–100%):** Exemplary rigour, zero diagram/code drift, incisive security & empirical evaluation, effortless live diff defence.
  - **Upper Second / 2:1 (60–69%):** Strong specs, clean `Protocol` seams, well-governed harness, accurate primary-source critique.
  - **Lower Second / 2:2 (50–59%):** Sound core artefact & implementation with minor gaps in edge cases, telemetry, or evaluation depth.
  - **Third Class (40–49%):** Meets threshold requirements with noticeable drift, shallow testing, or hesitant viva explanation.
  - **Fail (0–39%):** Unverifiable/broken build, tampered tests, fabricated telemetry, or inability to explain submitted code.

### Reassessment / Referral (Resit) Strategy

In line with UK university academic regulations, referred students have an **individualised resit route** (normally capped at **40%** unless Extenuating Circumstances apply) that never depends on absent teammates:

- **Failed A1 or A2:** Resubmit the individual artefact/audit addressing examiner feedback on a fresh Git branch.
- **Failed A3 (Team Capstone):** Replaced by an **individual mini-feature & post-mortem task** on `examples/waitlist-app/` (implementing one scoped requirement, contract test, security audit, and 1,000-word reflection).
- **Failed A4a or A4b:** Resit the unassisted 20-minute viva (covering the student's resubmitted code) and/or 90-minute closed-book scenario exam during the summer reassessment diet.

---

## 7. Quality Assurance, External Examining, EDI & Accessibility

- **External Examiner Moderation:** Draft exam paper (A4b), assessment briefs (A1–A3), viva rubric (A4a), and a stratified sample of marked submissions (all Fail, borderline, and representative First/2:1/2:2 scripts) are reviewed annually by the appointed External Examiner in accordance with the UK Quality Code.
- **EDI & Zero-Cost Access (Universal Design for Learning):**
  - Core textbook and code are **free and DRM-free** (`CC BY-SA 4.0` + `MIT`), available in **semantic HTML** (screen-reader & dark-mode compatible), **reflowable EPUB**, and **PDF** with embedded SIL OFL 1.1 fonts (**IBM Plex Sans**, **JetBrains Mono**).
  - Students without paid LLM API access may complete A2 using the **evaluator-only option** (see [`README.md`](README.md)).
  - Reasonable adjustments (e.g., extra time on A4b, written-prompt support during A4a viva, alternative diagram descriptions) are implemented in coordination with Student Support Services.
- **Reading List:** See full APA bibliography in [`mqa-table4-course-information.md`](mqa-table4-course-information.md) and textbook **Appendix C**.
