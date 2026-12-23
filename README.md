# From Blueprints to Agents

*The SDLC You Know, and the One That's Here*

**By Peter Ho (`@peterho-codes`) — adapted from `open-swe-book`**

![From Blueprints to Agents cover](ebook/cover.png)

A concise, practitioner-first ebook (~67,000 words) for working developers, analysts, and tech leads who want the core software development lifecycle artefacts without academic padding — and a clear, empirically grounded path into agentic software engineering.

- **Read online (free HTML):** https://peterho-codes.github.io/sdlc-ai-ebook/
- **Latest DRM-free release (EPUB, PDF & cover):** [GitHub Releases](https://github.com/peterho-codes/sdlc-ai-ebook/releases/latest)
- **For AI agents (`llms.txt` & full Markdown):** https://peterho-codes.github.io/sdlc-ai-ebook/llms.txt · [llms-full.txt](https://peterho-codes.github.io/sdlc-ai-ebook/llms-full.txt)
- **Companion code (MIT):** [`examples/waitlist-app/`](examples/waitlist-app/) (runs locally offline; tagged milestones `ch03`–`ch09`)

---

## Why This Book Exists

Before moving into industry as a data scientist, I spent **18 years teaching Software Engineering, Database Design, and Systems Analysis and Design** in higher education. I came back to write this adaptation because today's students can prompt a working prototype in seconds — and may graduate having never drawn a **Data Flow Diagram (DFD)** or a **UML diagram**, or heard of **Software Design Patterns**. Those artefacts were never pointless academic paperwork; they were habits of thinking clearly about boundaries, state, and change. With coding agents, they matter *more* than ever — not as static images in Word reports, but as version-controlled context, constraints, and tests beside the code.

---

## Book Structure

Every artefact built in Part I is reused in Part III — context diagrams, ADRs, UML `.mmd` files, Python `Protocol` seams, tests, and CI workflows become the agent's context, constraints, and verification harness.

| Part | Chapters | Focus |
|---|---|---|
| **Part I — The Traditional SDLC** | Ch 1–8 | Why software engineering, process models, requirements & NFRs, C4 & ADRs, Mermaid UML, Python design patterns, quality & AppSec baseline, Git/CI/CD & characterisation tests |
| **Part II — The Bridge** | Ch 9 | Turning diagrams, ADRs, specs, and patterns into executable agent context (`AGENTS.md`, drift checks, spec-driven development) |
| **Part III — The New SDLC** | Ch 10–13 | Vibe coding vs. agentic engineering, the five-layer harness & factory loop, agent-proof test suites, Least Agency security, the five operational SDLC loops, outcome economics & a 30-day adoption plan |
| **Appendices** | A–D | Running example built twice (human vs. agent diff & post-mortem), reusable templates, primary empirical reading list, and concise glossary |

---

## Companion App Quick Start

The running example — the **Event Sign-up & Waitlist Service** (`examples/waitlist-app/`) — uses Python 3.12+, `uv`, FastAPI, `ruff`, `mypy`, and `pytest`, with `InMemory`, `SQLite`, and optional managed `Postgres` repository adapters.

```bash
uv sync --directory examples/waitlist-app --all-groups
uv run --directory examples/waitlist-app ruff check .
uv run --directory examples/waitlist-app mypy src tests
uv run --directory examples/waitlist-app pytest -q

# Launch the FastAPI app locally (interactive Swagger UI at http://127.0.0.1:8000/docs)
uv run --directory examples/waitlist-app uvicorn waitlist_app.api.app:app --reload
```

*(By default the app uses `STORAGE_BACKEND=memory` and console logging — no database server, API account, or cloud hosting required.)*

---

## Building the Ebook Locally

All three editions (HTML via `mdbook`, DRM-free EPUB, and DRM-free A4 PDF) build from one source tree with bundled SIL OFL 1.1 fonts (**IBM Plex Sans** and **JetBrains Mono**) and pre-rendered Mermaid diagrams:

```bash
python scripts/check_drift.py
python scripts/verify_book.py
python scripts/build_book.py --formats html,epub,pdf
```

On Windows, run `scripts/setup_local_tools.ps1` once to install the portable toolchain under `.tools/`. On Linux, install `mdbook`, `@mermaid-js/mermaid-cli`, `pandoc`, and XeLaTeX (`texlive-xetex`, `texlive-lang-english`, `texlive-latex-extra`, `texlive-pictures`).

---

## For University Instructors (Accreditation-Ready Course Pack)

Ready-to-adopt course specifications, Student Learning Time (SLT) tables, assessment briefs, rubrics, and a 15-question unassisted viva bank live in [`docs/instructor-pack/`](docs/instructor-pack/README.md):

- **Master guide & lab setup:** [`docs/instructor-pack/README.md`](docs/instructor-pack/README.md)
- **Malaysia — MQA COPPA 2.0 Table 4** (`4` credits, `160.0` SLT hrs): [`mqa-table4-course-information.md`](docs/instructor-pack/mqa-table4-course-information.md)
- **UK — FHEQ Level 6 / QAA / BCS** (`15` CATS / `7.5` ECTS, `150.0` hrs): [`uk-module-specification.md`](docs/instructor-pack/uk-module-specification.md)
- **US / International — ABET CAC & EAC** (Appendix A syllabus + Criterion 4 CQI): [`abet-course-syllabus.md`](docs/instructor-pack/abet-course-syllabus.md)
- **Assessment briefs, rubric, AI policy & viva bank:** [`assessment-briefs-and-viva-bank.md`](docs/instructor-pack/assessment-briefs-and-viva-bank.md)

---

## Licences & Attribution

- **Prose, figures, Mermaid diagrams, cover art, and adapted templates:** **CC BY-SA 4.0** (DRM-free; see [`LICENSE-PROSE.md`](LICENSE-PROSE.md) and [`NOTICE.md`](NOTICE.md)). Adapted from *Software Engineering: Standing on the Shoulders of Giants* (`open-swe-book`, `1.0b16`, commit `a16935d`). Thomas Hastings and the original contributors have not reviewed or endorsed this adaptation.
- **Companion code (`examples/waitlist-app/`):** **MIT Licence** (see [`examples/waitlist-app/LICENSE`](examples/waitlist-app/LICENSE)).
- **Bundled fonts (`ebook/fonts/`):** **SIL Open Font Licence 1.1** (IBM Plex Sans & JetBrains Mono; full licence texts bundled alongside the font files).
- **Secondary conceptual reference:** Chapters 10–13 draw conceptually on Osmani, Saboo & Kartakis, *The New SDLC with Vibe Coding* (Google, May 2026), summarised in original prose with no reproduced figures, tables, or outlines; empirical claims cite primary studies directly (Appendix C).
