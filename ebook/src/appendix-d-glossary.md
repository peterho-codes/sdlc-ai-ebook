# Appendix D. Glossary

A quick-reference glossary of core software engineering and agentic-engineering terms used across this book. Chapter numbers point to where each concept is introduced in full.

- **Acceptance Criteria** — Concrete, testable conditions stating when a user story or use case counts as done, often written in `Given` / `When` / `Then` form *(Ch 3)*.
- **Adapter Pattern** — A wrapper translating between your application's internal interface (`Protocol`) and an external library or service such as an email API or webhook sender *(Ch 6)*.
- **ADR (Architecture Decision Record)** — A short, version-controlled note capturing one architectural choice, its context, alternatives considered, and consequences *(Ch 4)*.
- **Agent Harness** — The rules, tools, sandboxes, lifecycle hooks, and observability wrapped around a language model (`Agent = Model + Harness`) to make it reliable *(Ch 11)*.
- **AST (Abstract Syntax Tree)** — A structured tree representation of source code parsed without running it; used by `scripts/check_drift.py` to compare Python enums and `Protocol` methods against Mermaid diagrams *(Ch 9)*.
- **Automation Bias (`ASI09`)** — Over-trusting polished summaries or green badges produced by an automated system instead of checking underlying evidence *(Ch 11)*.
- **C4 Model** — A four-level map of software architecture (Context, Containers, Components, Code). This book focuses on Level 1 (Context) and Level 2 (Containers) in Mermaid *(Ch 4)*.
- **Characterisation Test** — A test that locks in what existing code *currently* does before refactoring, ensuring unintended behaviour changes fail immediately *(Ch 8)*.
- **Comprehension Debt** — The gap between how much code a team has merged (often via coding agents) and how much of it humans actually understand and can debug *(Ch 11)*.
- **Contract Test** — A parametrised test suite run identically against every implementation of an interface (for example `InMemory`, `SQLite`, and `Postgres` repositories) so adapters never diverge *(Ch 7)*.
- **DFD (Data Flow Diagram)** — A classic Systems Analysis and Design diagram showing external entities, processes, and data stores. A Level-0 DFD maps directly to a modern C4 Context diagram *(Ch 4)*.
- **Drift** — Divergence between living documentation (specs, diagrams, `AGENTS.md`) and the actual source code or tests *(Ch 9)*.
- **Essential vs. Accidental Complexity** — Brooks's distinction between complexity forced by the problem domain (*essential*) and friction created by our own tools, shortcuts, or structure (*accidental*) *(Ch 1)*.
- **Factory Pattern** — A composition root (`factory.py`) that wires concrete adapters and strategies from configuration so core services stay decoupled from vendor SDKs *(Ch 6)*.
- **Goodhart's Law** — *"When a measure becomes a target, it ceases to be a good measure"* — why team KPIs pair throughput metrics with quality/stability ballast metrics *(Ch 13)*.
- **Idempotency Key** — A client-supplied request token (`Idempotency-Key`) ensuring that retrying the same operation returns the original result instead of creating duplicates *(Ch 3)*.
- **INVEST** — Checklist for well-formed user stories: Independent, Negotiable, Valuable, Estimable, Small, and Testable *(Ch 3)*.
- **Least Agency** — Granting an autonomous agent only the narrowest tools, filesystem access, network egress, and credential lifetime required for the current task *(Ch 11)*.
- **Mermaid (`.mmd`)** — Plain-text diagram notation rendered from Git into SVG/PDF so architecture and UML diagrams stay diffable beside code *(Ch 4–5)*.
- **MoSCoW** — Requirements prioritisation method dividing scope into *Must*, *Should*, *Could*, and *Won't (this release)* *(Ch 3)*.
- **Mutation Testing** — Deliberately introducing a small defect into production code (for example flipping `<=` to `<`) to check whether at least one test actually catches it *(Ch 11)*.
- **NFR (Non-Functional Requirement)** — A measurable quality constraint — such as latency, idempotency, auditability, authorisation, or SSRF protection — describing *how well* a system must behave *(Ch 3)*.
- **Observer Pattern** — Decoupling event producers from side-effect listeners (such as console logs or webhooks) so notifications can be added without editing core domain logic *(Ch 6)*.
- **Prompt Injection (`LLM01` / `ASI01`)** — Untrusted text inside an issue, PR comment, log, or dependency that attempts to override an agent's instructions or exfiltrate secrets *(Ch 11)*.
- **Protocol (`typing.Protocol`)** — Python's structural interface mechanism defining required method signatures without forcing inheritance *(Ch 6)*.
- **Repository Pattern** — An interface isolating persistence queries (`EventRepository`) from domain and service logic so local SQLite and cloud Postgres swap seamlessly *(Ch 6)*.
- **SSRF (Server-Side Request Forgery)** — A vulnerability where an attacker tricks a server into calling internal or cloud-metadata addresses (such as `169.254.169.254`), including via HTTP `3xx` redirects *(Ch 7, 11)*.
- **Strategy Pattern** — Encapsulating interchangeable policies (such as FIFO vs. VIP waitlist promotion) behind a shared interface so new policies require no edits to existing orchestration code *(Ch 6)*.
- **TDD (Test-Driven Development)** — Writing a failing test first (*Red*), implementing minimal code to pass (*Green*), then tidying safely (*Refactor*) *(Ch 2)*.
- **Worktree (`git worktree`)** — A second checked-out working directory sharing the same Git object store, allowing parallel coding agents to edit separate branches without colliding *(Ch 11)*.

---

*Licence note: This glossary is original writing released under **CC BY-SA 4.0**.*
