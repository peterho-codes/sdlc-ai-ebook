# Appendix C. Further Reading

This curated bibliography pairs a recommended reading shelf for the agentic era with the Open Resources from *Software Engineering: Standing on the Shoulders of Giants* (`open-swe-book`, `1.0b16`, commit `a16935d`; [swebook.org](https://www.swebook.org)) and the primary empirical studies and security frameworks cited in Parts II and III. It prioritises primary sources and enduring standards over secondary summaries.

---

## Recommended Reading: Books & Courses for the Agentic Era

- **[Designing Data-Intensive Applications](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781491903063/)** (Martin Kleppmann): Builds the architectural judgement needed to spot concurrency bugs, replication lag, and data-integrity flaws in AI-generated backends.
- **[Domain-Driven Design](https://martinfowler.com/bliki/DomainDrivenDesign.html)** (Eric Evans): Teaches you how to define strict bounded contexts and domain rules so coding agents do not leak business logic across module boundaries.
- **[Just Enough Software Architecture](https://www.georgefairbanks.com/book/)** (George Fairbanks): Shows how to calibrate architectural rigour based on risk, preventing both over-engineering and agent-induced structural bloat.
- **[Working Effectively with Legacy Code](https://understandlegacycode.com/blog/key-points-of-working-effectively-with-legacy-code/)** (Michael Feathers): Equips you with techniques — such as finding seams to isolate dependencies — to test and safely modify large blocks of unfamiliar, AI-generated code.
- **[Refactoring](https://martinfowler.com/books/refactoring.html)** (Martin Fowler): Gives you a catalogue of behaviour-preserving transformations to diagnose structural code smells and guide agents through safe, incremental clean-ups.
- **[Test-Driven Development: By Example](https://www2.cs.uh.edu/~rsingh/documents/software_design/TDD.pdf)** (Kent Beck): Establishes the discipline of writing executable specifications first, serving as the primary verification guardrail before letting an LLM generate implementations.
- **[Design Patterns: Elements of Reusable Object-Oriented Software](https://www.oreilly.com/library/view/design-patterns-elements/0201633612/)** (Gamma, Helm, Johnson & Vlissides): Provides a precise, shared design vocabulary that lets you prompt and review structural solutions in a few words rather than vague prose.
- **[Threat Modeling: Designing for Security](https://shostack.org/books/threat-modeling-book-2nd-edition)** (Adam Shostack): Shifts focus from syntax-level bugs to system-level trust boundaries, helping you catch architectural vulnerabilities that LLMs routinely miss.
- **[Software Engineering at Google](https://research.google/pubs/software-engineering-at-google/)** (Winters, Manshreck & Wright): Covers maintainability, code review, and CI/CD practices over time — skills that become critical when AI accelerates code volume.
- **[Agentic AI: From First Principles to Production](https://haggair.github.io/agentic-ai-course/)** (Haggai Roitman): Open CC BY-SA 4.0 lecture series (35 decks, 2,108 slides across 6 parts) accompanying *The Hitchhiker's Guide to Agentic AI: From Foundations to Systems*, progressing from transformers and RL methods to MCP, A2A, and production multi-agent systems with linked runnable notebooks.

---

## Part I — Classic Software Engineering & Cut Deep-Dive Topics

### Foundations, Complexity & Ethics

- **Brooks (1987),** *"No Silver Bullet — Essence and Accident in Software Engineering,"* *IEEE Computer* 20(4) ([doi.org](https://doi.org/10.1109/MC.1987.1663532)). Essential versus accidental complexity: tools compress syntax friction, never problem ambiguity.
- **Dijkstra (1970),** *"Notes on Structured Programming"* (EWD249) ([PDF](https://www.cs.utexas.edu/users/EWD/ewd02xx/EWD249.PDF)). Origin of the rule that testing reveals the presence of bugs, never their absence.
- **Leveson & Turner (1993),** *"An Investigation of the Therac-25 Accidents,"* *IEEE Computer* 26(7) ([PDF](https://web.stanford.edu/class/cs240/old/sp2014/readings/therac-25.pdf)). Race conditions, missing hardware interlocks, and misplaced trust in reused software.
- **ACM Code of Ethics and Professional Conduct** ([acm.org](https://www.acm.org/code-of-ethics)). Concise baseline for public-safety duties and professional conduct.

### Processes, Requirements & Use Cases

- **Royce (1970),** *"Managing the Development of Large Software Systems"* ([PDF](https://www.cs.umd.edu/class/spring2003/cmsc838p/Process/waterfall.pdf)). Misread as strict waterfall; actually warns single-pass sequential delivery fails without iteration.
- **Agile Manifesto (2001)** ([agilemanifesto.org](https://agilemanifesto.org/)) & **Schwaber & Sutherland (2020), *The Scrum Guide*** ([scrumguides.org](https://scrumguides.org/scrum-guide.html)). Canonical agile values and Scrum accountabilities.
- **Boehm & Basili (2001),** *"Software Defect Reduction Top 10 List,"* *IEEE Computer* 34(1) ([PDF](https://www.cs.umd.edu/projects/SoftEng/ESEG/papers/82.78.pdf)). Cost-of-change evidence and peer reviews catching roughly 60% of defects.
- **Wake (2003),** *"INVEST in Good Stories, and SMART Tasks"* ([xp123.com](https://xp123.com/articles/invest-in-good-stories-and-smart-tasks/)). Original INVEST story checklist.
- **Jacobson & Cockburn,** *Use-Case Foundation* v1.1 ([PDF](https://alistaircockburn.com/Use%20Case%20Foundation.pdf)) & **Cucumber Gherkin Reference** ([cucumber.io](https://cucumber.io/docs/gherkin/reference/)). Actors, goals, extensions, and `Given` / `When` / `Then` syntax.

### Architecture, C4, 4+1, ADRs & UML

- **Parnas (1972),** *"On the Criteria To Be Used in Decomposing Systems into Modules,"* *CACM* 15(12) ([dl.acm.org](https://dl.acm.org/doi/10.1145/361598.361623)). Information hiding and isolating volatile decisions behind stable interfaces.
- **Brown,** *The C4 Model for Visualising Software Architecture* ([c4model.com](https://c4model.com/)). Context and Container views adapted to Mermaid in Chapter 4.
- **Kruchten (1995),** *"Architectural Blueprints — The 4+1 View Model,"* *IEEE Software* 12(6) ([PDF](https://www.cs.ubc.ca/~gregor/teaching/papers/4+1view-architecture.pdf)). Aligns logical, development, process, and physical views around scenarios.
- **Nygard (2011),** *"Documenting Architecture Decisions."* Origin of lightweight, versioned Architecture Decision Records (ADRs).
- **OMG UML 2.5.1** ([omg.org](https://www.omg.org/spec/UML/2.5.1/)) & **Mermaid Docs** ([mermaid.js.org](https://mermaid.js.org/intro/)). Formal UML semantics paired with this book's plain-text notation.

### Design Patterns & Refactoring

- **Gamma, Helm, Johnson & Vlissides (1994),** *Design Patterns* (Addison-Wesley). Original catalogue defining Strategy, Factory, and Adapter; free overviews at [refactoring.guru](https://refactoring.guru/design-patterns).
- **Fowler,** *Patterns of Enterprise Application Architecture* ([martinfowler.com](https://martinfowler.com/eaaCatalog/)) & *Refactoring* ([refactoring.com](https://refactoring.com/catalog/)). Repository separation and small, behaviour-preserving refactors.

### Static Checking, Testing & Cut Chapter 7 Deep-Dive Topics

- **Google Code Review Guide** ([google.github.io](https://google.github.io/eng-practices/review/)), **Sadowski et al. (2018),** *"Lessons from Building Static Analysis Tools at Google,"* *CACM* 61(4) ([cacm.acm.org](https://cacm.acm.org/research/lessons-from-building-static-analysis-tools-at-google/)), & **Hypothesis** ([hypothesis.readthedocs.io](https://hypothesis.readthedocs.io/)). Review ergonomics, low false-positive rates, and Python property-based testing.

Chapter 7 omits formal coverage and interaction-testing theory to stay focused on everyday baselines. For avionics, medical, or other safety-critical systems, read these primary sources:

- **Control-flow graphs & cyclomatic complexity:** **McCabe (1976),** *"A Complexity Measure,"* *IEEE TSE* SE-2(4) ([doi.org](https://doi.org/10.1109/TSE.1976.233837)), and **Watson & McCabe (1996),** *NIST SP 500-235: Structured Testing* ([PDF](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication500-235.pdf)) — basis-path testing and the complexity-10 threshold.
- **MC/DC:** **Hayhurst, Veerhusen, Chilenski & Rierson (2001),** *"A Practical Tutorial on Modified Condition/Decision Coverage,"* NASA/TM-2001-210876 ([ntrs.nasa.gov](https://ntrs.nasa.gov/citations/20010057789)) — independence pairs and *N* + 1 counts mandated at RTCA DO-178C Level A.
- **Combinatorial testing:** **Kuhn, Kacker & Lei (2010),** *NIST SP 800-142: Practical Combinatorial Testing* ([csrc.nist.gov](https://csrc.nist.gov/pubs/sp/800/142/final)) — covering arrays showing how pairwise and *t*-way checks catch multi-parameter faults.
- **Course companion:** **Ammann & Offutt,** *Introduction to Software Testing* ([cs.gmu.edu](https://cs.gmu.edu/~offutt/softwaretest/)) — open notes on graph, logic, and input-space coverage.

### Application Security, Git, CI/CD & Legacy Characterisation Testing

- **OWASP Top 10:2025** ([owasp.org/Top10](https://owasp.org/Top10/)) & **ASVS 5.0** ([owasp.org](https://owasp.org/www-project-application-security-verification-standard/)). Vulnerability taxonomy and verification checklist behind Chapter 7.
- **Chacon & Straub,** *Pro Git* (2nd ed.) ([git-scm.com](https://git-scm.com/book/en/v2)). Git's object model, branching, and history hygiene.
- **Fowler,** *"Continuous Integration"* ([martinfowler.com](https://martinfowler.com/articles/continuousIntegration.html)) & *"StranglerFigApplication"* ([martinfowler.com](https://martinfowler.com/bliki/StranglerFigApplication.html)). Mainline integration and incremental legacy replacement.
- **Feathers (2004),** *Working Effectively with Legacy Code* ([informit.com](https://www.informit.com/store/working-effectively-with-legacy-code-9780131177055)). Characterisation testing and seams before modifying untested code.

---

## Part II & Part III — Primary Empirical Studies & Security Frameworks

Every empirical claim and threat code in Chapters 9–13 traces to a primary source:

- **Peng, Kalliamvakou, Cihon & Demirer (2023).** *"The Impact of AI on Developer Productivity: Evidence from GitHub Copilot."* ([arXiv:2302.06590](https://arxiv.org/abs/2302.06590)) — Lab RCT (*n* = 95) building a greenfield HTTP server in JavaScript: treatment finished **55.8% faster** (~71 min vs. ~161 min).
- **Cui, Demirer, Jaffe, Musolff, Peng & Salz (2024; *Management Science*, 2026).** *"The Effects of Generative AI on High-Skilled Work: Evidence from Three Field Experiments with Software Developers."* — Corporate field RCTs across Microsoft, Accenture, and a Fortune 100 manufacturer (*n* = 4,867): **26.08% more completed tasks**, concentrated among less-experienced developers.
- **Becker, Rush, Barnes & Rein (METR, July 2025).** *"Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity."* ([metr.org](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) · [arXiv:2507.09089](https://arxiv.org/abs/2507.09089)) — 16 experienced open-source developers across 246 tasks on familiar repositories: **19% longer** with AI, versus **24% predicted** and **20% perceived faster**.
- **Pearce, Ahmad, Tan, Dolan-Gavitt & Karri (IEEE S&P, 2022).** *"Asleep at the Keyboard? Assessing the Security of GitHub Copilot's Code Contributions."* ([arXiv:2108.09293](https://arxiv.org/abs/2108.09293)) — 89 CWE scenarios, 1,689 generated programs: roughly **40%** contained vulnerabilities.
- **Perry, Srivastava, Kumar & Boneh (ACM CCS, 2023).** *"Do Users Write More Insecure Code with AI Assistants?"* ([arXiv:2211.03622](https://arxiv.org/abs/2211.03622)) — Controlled user study: AI-assisted participants wrote less secure code while reporting higher confidence in its security.
- **Yang, Jimenez, Wettig, Lieret, Yao, Narasimhan & Press (NeurIPS, 2024).** *"SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering."* ([swebench.com](https://www.swebench.com/)) — Purpose-built editing and feedback interfaces lifted the same model to **12.5%** (**12.29%** exact) `pass@1` on SWE-bench.
- **GitClear (2025).** *AI Copilot Code Quality: 2025 Research.* ([gitclear.com](https://www.gitclear.com/ai_assistant_code_quality_2025_research)) — 211 million changed lines (2020–2024): moved code fell from **24.1%** to **9.5%**; copy/paste rose from **8.3%** to **12.3%**.
- **Google DORA (2024; 2025).** *Accelerate State of DevOps Report* (2024) & *State of AI-Assisted Software Development* (2025) ([dora.dev](https://dora.dev/)). 2024: **−1.5% throughput** and **−7.2% stability** per 25% AI adoption rise. 2025: positive throughput, persistent negative stability correlation — an **amplifier** of existing habits.
- **OWASP GenAI Security Project.** *Top 10 for LLM Applications* (`LLM01`–`LLM10`) & *Top 10 for Agentic Applications* (`ASI` series) ([owasp.org](https://owasp.org/)). Threat taxonomies anchoring prompt-injection, secret-leakage, unbounded-consumption, tool-misuse, and context-poisoning controls.
- **Strathern (1997) & Goodhart (1975).** Strathern, *"Improving Ratings,"* *European Review* 5(3), pp. 305–321 (adapting Goodhart's 1975 monetary-policy observation) — *"when a measure becomes a target, it ceases to be a good measure,"* grounding Chapter 13's ballast metrics.

---

## Conceptual Secondary Reference

Chapters 10–13 engage conceptually with **Osmani, Saboo & Kartakis (Google, May 2026),** *The New SDLC with Vibe Coding*. No figures, tables, section outlines, or extended passages are reproduced; ideas are synthesised independently in original prose, with empirical claims traced directly to the primary studies above.

---

*Licence note: This appendix is licensed under **CC BY-SA 4.0** (matching `open-swe-book`). External resources remain under their respective licences.*
