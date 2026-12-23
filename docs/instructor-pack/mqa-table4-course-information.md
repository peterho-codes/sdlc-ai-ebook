# MQA COPPA 2.0 — Table 4: Course Information Form

*Aligned to the Malaysian Qualifications Agency (MQA) Code of Practice for Programme Accreditation (COPPA 2.0), Malaysian Qualifications Framework (MQF 2.0), and Programme Standards: Computing.*

---

## Items 1–11: Core Course Metadata

| Item | Field | Specification |
|---|---|---|
| **1.** | **Name of Course** | Software Engineering in the Agentic Era |
| **2.** | **Course Code** | `SE-301` *(Postgraduate adaptation: `SE-501`, see Item 18)* |
| **3.** | **Classification** | Major Core (Bachelor of Software Engineering / Computer Science, MQF Level 6) |
| **4.** | **Synopsis** | This course equips students with durable software engineering foundations — requirements and non-functional requirements (NFRs), C4 and UML modelling in plain-text Mermaid, lightweight Architecture Decision Records (ADRs), Python `Protocol` design patterns, automated testing, application security baselines, CI/CD, and characterisation tests — and directly bridges those artefacts into disciplined agentic software engineering. Using a single evolving Python/FastAPI service (*Event Sign-up & Waitlist Service*), students construct, govern, audit, and defend software built both manually and with coding agents under Least Agency security controls, empirical evaluation, and anti-Goodhart outcome metrics. |
| **5.** | **Name(s) of Academic Staff** | *[To be completed by faculty / module leader]* |
| **6.** | **Semester and Year Offered** | Year 3, Semester 1 (or Year 4, Semester 1) — 14 teaching weeks + Final Assessment period |
| **7.** | **Credit Value** | **4 Credits** (`160.0` hours Student Learning Time; `1 credit = 40.0 SLT hrs`) |
| **8.** | **Prerequisite / Co-requisite** | Intermediate Object-Oriented Programming (Python preferred), Data Structures & Algorithms, Basic Git, and Introductory Web/HTTP Systems |
| **9.** | **Course Learning Outcomes (CLOs)** | Listed below with MQF 2.0 clusters and Bloom's Revised Taxonomy levels |
| **10.** | **Mapping to PLOs** | See CLO–PLO Mapping Matrix below |
| **11.** | **Teaching & Assessment Alignment** | See CLO–Teaching–Assessment Matrix below |

### Item 9: Course Learning Outcomes (CLOs)

| CLO | Statement (Upon completing this course, students will be able to:) | Bloom's Taxonomy | MQF 2.0 Cluster(s) |
|---|---|---|---|
| **CLO 1** | **Formulate** verifiable software specifications, measurable NFRs, C4/UML Mermaid diagrams, and lightweight ADRs for a real-world web service. | `C5` Evaluate / `C6` Create | `C2` Cognitive Skills; `C3C` Communication Skills |
| **CLO 2** | **Construct** modular, testable services employing interface seams (`Protocol`, Repository, Strategy, Observer, Adapter, Factory), static analysis, automated contract tests, and CI/CD pipelines. | `C6` Create / `P4` Mechanism | `C3A` Practical Skills; `C3D` Digital Skills |
| **CLO 3** | **Design and govern** an agentic engineering harness (`AGENTS.md`, AST drift guards, bounded loops, agent-proof test suites, Least Agency controls) to deliver features safely with coding agents. | `C6` Create | `C3D` Digital Skills; `C3F` Leadership, Autonomy & Responsibility |
| **CLO 4** | **Evaluate** primary empirical research, security failure modes (OWASP LLM/Agentic, SSRF, unsafe client defaults), professional ethics, and outcome metrics to defend engineering trade-offs orally and in writing without comprehension debt. | `C5` Evaluate / `A4` Organise | `C1` Knowledge & Understanding; `C3B` Interpersonal Skills; `C5` Ethics & Professionalism |

### Item 10: CLO–PLO Mapping Matrix

*(Standard 8-PLO Bachelor of Software Engineering / Computing profile aligned to MQF 2.0. Key: **3** = Strong / Assessed directly · **2** = Moderate / Reinforced · **1** = Introduced)*

| CLO | PLO1 *(Knowledge, C1)* | PLO2 *(Cognitive, C2)* | PLO3 *(Practical, C3A)* | PLO4 *(Interpersonal, C3B)* | PLO5 *(Communication, C3C)* | PLO6 *(Digital, C3D)* | PLO7 *(Leadership/Autonomy, C3F)* | PLO8 *(Ethics & Prof., C5)* |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **CLO 1** | 2 | **3** | 2 | 1 | **3** | 2 | 1 | — |
| **CLO 2** | 2 | 2 | **3** | 1 | 1 | **3** | 1 | — |
| **CLO 3** | 1 | 2 | **3** | 1 | 2 | **3** | **3** | 2 |
| **CLO 4** | **3** | **3** | 1 | **3** | **3** | 1 | 2 | **3** |

### Item 11: Alignment of CLOs, Teaching Methods & Assessment

| CLO | Teaching & Learning Methods | Assessment Component(s) | Weight Mapped |
|---|---|---|---:|
| **CLO 1** | Interactive lectures, modelling studios, spec peer-critique (Ch 1–5) | A1 Portfolio, A3 Capstone, A4b Exam | 25% |
| **CLO 2** | Guided Python labs (`ch03`–`ch08`), code-review clinics (Ch 6–8) | A1 Portfolio, A3 Capstone, A4a Viva | 25% |
| **CLO 3** | Controlled agentic lab (`ch09`), harness & drift-check studio (Ch 9–12) | A2 Agentic Lab, A3 Capstone | 25% |
| **CLO 4** | Case seminars (Therac-25, METR, DORA), security audit, viva (Ch 1, 7, 10–13) | A2 Security Audit, A3 Post-Mortem, A4a Viva, A4b Exam | 25% |

---

## Item 12: Transferable Skills (MQF 2.0)

- **Cognitive & Problem-Solving:** Translating ambiguous stakeholder needs into testable invariants and ADRs; debugging subtle concurrency and security faults.
- **Digital & Technical Literacy:** Modern Python 3.12+ toolchain (`uv`, FastAPI, `ruff`, `mypy`, `pytest`), plain-text Mermaid diagrams, Git worktrees, CI/CD pipelines, and safe coding-agent governance.
- **Communication & Interpersonal:** Conducting constructive human and AI-assisted PR reviews, writing concise post-mortems, and defending technical diffs live under questioning.
- **Autonomy, Responsibility & Ethics:** Applying safety-critical engineering lessons (Therac-25), Least Agency security controls, honest telemetry reporting, and academic integrity around AI tools.

---

## Item 13: Distribution of Student Learning Time (SLT)

*(All hours expressed to one decimal place. `F2F` = Face-to-Face supervised contact; `NF2F` = Non-Face-to-Face guided/independent learning. `L` = Lecture, `P` = Practical / Lab Studio.)*

| Week | Course Content / Topic *(Textbook Reference)* | F2F: L (h) | F2F: P (h) | Guided NF2F (h) | Independent NF2F (h) | Total SLT (h) |
|---:|---|---:|---:|---:|---:|---:|
| 1 | Why Software Engineering: Complexity, Iron Triangle & Therac-25 Ethics *(Ch 1)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 2 | Process Models: Waterfall, V-Model, Agile/Scrum & TDD *(Ch 2)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 3 | Requirements, Use Cases, MoSCoW & Explicit NFRs *(Ch 3; App B.4; tag `ch03`)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 4 | System Context, C4 Levels 1–2 in Mermaid & Lightweight ADRs *(Ch 4; App B.2–B.3; tag `ch04`)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 5 | Living UML in Mermaid: Class, State & Sequence Diagrams *(Ch 5; tag `ch05`)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 6 | Design Patterns & Python `Protocol` Seams *(Ch 6; tag `ch06`)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 7 | Quality: Reviews, Static Checks, Contract Tests & AppSec Baseline *(Ch 7; tag `ch07`)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 8 | Git Workflows, CI/CD, Serverless Persistence & Characterisation Tests *(Ch 8; tag `ch08`)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 9 | The Bridge: Diagrams & ADRs as Agent Context (`AGENTS.md`, Drift Control) *(Ch 9; App B.1; tag `ch09`)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 10 | From Vibe Coding to Agentic Engineering & Primary Evidence *(Ch 10; App C)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 11 | The Five-Layer Harness, Factory Loop, Agent-Proof Tests & Least Agency *(Ch 11)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 12 | The Five Operational SDLC Loops & AI-Assisted Code Review *(Ch 12; App B.5)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 13 | Economics, Anti-Goodhart Metrics & 30-Day Adoption Plan *(Ch 13; App A)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| 14 | Running Example "Built Twice" Post-Mortem & Capstone Integration *(App A)* | 2.0 | 2.0 | 2.0 | 2.0 | 8.0 |
| **Sub** | **Subtotal — Teaching & Learning Activities (Weeks 1–14)** | **28.0** | **28.0** | **28.0** | **28.0** | **112.0** |

### Assessment SLT Breakdown

| Assessment Component | Weight (%) | Type | F2F (h) | NF2F Prep/Work (h) | Total SLT (h) |
|---|---:|---|---:|---:|---:|
| **A1.** Part I Artefact Portfolio *(Individual, Week 8)* | 20% | Continuous | 0.0 | 10.0 | 10.0 |
| **A2.** Controlled Agentic Lab & Security Audit *(Individual, Week 11)* | 20% | Continuous | 0.0 | 10.0 | 10.0 |
| **A3.** Team Capstone — "Built Twice" + Post-Mortem *(Team of 3–4, Week 14; ±15% indiv. modifier)* | 30% | Continuous | 1.0 | 17.0 | 18.0 |
| **Subtotal — Continuous Assessment** | **70%** | | **1.0** | **37.0** | **38.0** |
| **A4a.** Unassisted Live Code-Walkthrough Viva *(Individual, 20–30 min)* | 10% | Final | 0.5 | 3.5 | 4.0 |
| **A4b.** Closed-Book Scenario Examination *(Individual, 90 min)* | 20% | Final | 1.5 | 4.5 | 6.0 |
| **Subtotal — Final Assessment** | **30%** | | **2.0** | **8.0** | **10.0** |

### SLT Grand Total Verification

| Summary Category | Hours |
|---|---:|
| Total F2F (Lectures `28.0` + Practicals `28.0` + Assessment `3.0`) | **59.0** |
| Total NF2F (Guided `28.0` + Independent `28.0` + Assessment `45.0`) | **101.0** |
| **Grand Total Student Learning Time (SLT)** | **160.0** |
| **Calculated Credit Value (`160.0 ÷ 40.0`)** | **4.00 Credits** |

---

## Item 14: Assessment Methods, Hurdle & Moderation Policy

- **Weighting:** **70% Continuous Assessment** (`A1: 20%`, `A2: 20%`, `A3: 30%`) / **30% Final Assessment** (`A4a Viva: 10%`, `A4b Exam: 20%`).
- **Passing & Hurdle Rule:** Overall course pass mark is **50%** *(or institutional grading scale)*. Students must also obtain **at least 50% on A4 (`A4a + A4b`)** to verify individual attainment free of AI assistance (comprehension-debt safeguard).
- **Individual Accountability in Teamwork:** A3 marks apply a documented ±15% individual modifier tied to Git commit history, PR review participation, and structured peer evaluation (full formula in [`assessment-briefs-and-viva-bank.md`](assessment-briefs-and-viva-bank.md)).
- **Quality Assurance & Moderation:** Pre-moderation of A4b exam paper and rubric by an independent internal/external examiner; double-blind moderation of borderline scripts and at least 10% of Distinction/Fail submissions.

---

## Items 15–16: Main & Additional References (APA 7th)

### Main Reference (Open Educational Resource — Zero Student Cost)

- Ho, P. (`@peterho-codes`). (2026). *From Blueprints to Agents — The SDLC You Know, and the One That's Here* (`v1.1.0`). CC BY-SA 4.0 adaptation of *Software Engineering: Standing on the Shoulders of Giants* (`open-swe-book`, `1.0b16`, commit `a16935d`; © 2026 Thomas Hastings). https://github.com/peterho-codes/sdlc-ai-ebook · https://peterho-codes.github.io/sdlc-ai-ebook/

### Additional References (Primary Empirical Studies & Standards)

- Becker, J., Rush, N., Barnes, E., & Rein, D. (2025). *Measuring the impact of early-2025 AI on experienced open-source developer productivity* (arXiv:2507.09089). METR. https://arxiv.org/abs/2507.09089
- Brooks, F. P., Jr. (1987). No silver bullet — Essence and accident in software engineering. *IEEE Computer*, 20(4), 10–19. https://doi.org/10.1109/MC.1987.1663532
- Cui, Z., Demirer, M., Jaffe, S., Musolff, L., Peng, S., & Salz, T. (2026). The effects of generative AI on high-skilled work: Evidence from three field experiments with software developers. *Management Science*.
- DORA. (2024; 2025). *Accelerate State of DevOps Report* (2024) & *State of AI-Assisted Software Development* (2025). Google Cloud. https://dora.dev/
- Feathers, M. (2004). *Working effectively with legacy code*. Prentice Hall.
- Leveson, N. G., & Turner, C. S. (1993). An investigation of the Therac-25 accidents. *IEEE Computer*, 26(7), 18–41.
- OWASP GenAI Security Project. (2025). *OWASP Top 10 for LLM Applications & Top 10 for Agentic Applications*. https://owasp.org/
- Pearce, H., Ahmad, B., Tan, B., Dolan-Gavitt, B., & Karri, R. (2022). Asleep at the keyboard? Assessing the security of GitHub Copilot's code contributions. *IEEE Symposium on Security and Privacy (S&P)*. https://arxiv.org/abs/2108.09293
- Perry, N., Srivastava, M., Kumar, D., & Boneh, D. (2023). Do users write more insecure code with AI assistants? *ACM CCS*. https://arxiv.org/abs/2211.03622
- Yang, J., Jimenez, C. E., Wettig, A., Lieret, K., Yao, S., Narasimhan, K., & Press, O. (2024). SWE-agent: Agent-computer interfaces enable automated software engineering. *Advances in Neural Information Processing Systems (NeurIPS)*. https://www.swebench.com/

---

## Items 17–18: Special Requirements & Other Additional Information

- **Special Resources / Software:** Python 3.12+, `uv`, Git, Mermaid CLI (`mmdc`, optional for local PDF export), VS Code or equivalent editor. All tests run locally offline using `InMemory` and `SQLite` adapters; paid LLM API keys are **not** mandatory (see equitable evaluator-only option in [`README.md`](README.md)).
- **Postgraduate Uplift (`SE-501`, MQF Level 7):** When offered at Master's level, add a critical literature review comparing two primary empirical studies from Appendix C and require teams to author a custom AST/CI governance gate beyond `scripts/check_drift.py`.
- **MQA Area 7 Continuous Quality Improvement (CQI):** Target KPI ≥ 70% of students scoring ≥ 60% per individual CLO; ≥ 85% passing the A4 hurdle. Action plans logged annually prior to re-offer.
- **Note on Secondary Conceptual Reference:** Textbook Chapters 10–13 draw conceptually on Osmani, Saboo & Kartakis (*The New SDLC with Vibe Coding*, Google, May 2026) in original prose with primary empirical citations; no figures, tables, or outlines are reproduced.
