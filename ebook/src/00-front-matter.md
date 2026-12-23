# From Blueprints to Agents

*The SDLC You Know, and the One That's Here*

![From Blueprints to Agents cover](assets/cover.png)

- **Author / Edition:** Peter Ho (`@peterho-codes`) — adapted from `open-swe-book` *(First Edition — `v1.3.0`)*
- **Read Online (HTML):** https://peterho-codes.github.io/sdlc-ai-ebook/
- **Companion Repository:** https://github.com/peterho-codes/sdlc-ai-ebook *(see `examples/waitlist-app/`)*
- **Run Companion App Locally:** `uv run --directory examples/waitlist-app uvicorn waitlist_app.api.app:app --reload` *(opens `http://127.0.0.1:8000/docs`)*

---

## Author's Note: Why I Came Back to Software Engineering

Before transitioning into my current role as a data scientist, I spent eighteen years in higher education teaching **Software Engineering**, **Database Design**, and **Systems Analysis and Design**. In those classrooms, students learned to wrestle with a blank whiteboard before opening an editor: tracing boundaries on a **Data Flow Diagram (DFD)**, mapping lifecycles and interactions in **UML**, and debating why a **Design Pattern** existed before writing the class that used it.

What pulled me back to revisit software engineering today is a quiet worry. A student starting out right now can prompt a coding agent with three sentences and watch a working prototype appear in seconds. It is entirely possible for that student — or a junior developer joining their first team — to graduate having **never drawn a DFD or a UML diagram**, and having **never heard of Software Design Patterns**.

Those artefacts were never pointless classroom paperwork. They were habits for thinking clearly about system boundaries, data flow, illegal states, security seams, and the cost of changing your mind six months later. Ironically, in an era of coding agents, they matter *more* than ever — just not as static diagrams buried inside graded Word reports. Written in plain text and kept beside the code, they become the exact context, constraints, and verification harness that keep coding agents from generating fast, fragile chaos.

Whether you are a **student** who never got the chance to draw them, a **working engineer** dusting off the fundamentals, or a **fellow lecturer** rethinking how to teach software engineering today, I hope this book bridges the discipline you need with the tools that are already here.

---

## About This Edition

This book is written for **final-year computing students who already know how to code, working developers, business and systems analysts, and tech leads** — as well as fellow lecturers teaching software engineering — who want two things without academic padding:

1. A crisp, practitioner-first refresher on the **core SDLC artefacts** that actually earn their keep — requirements and non-functional requirements (NFRs), context and C4 diagrams, UML in plain-text Mermaid, architectural seams and design patterns, static checks, testing, security baselines, Git workflows, CI/CD, and characterisation tests (**Part I**, Chapters 1–8).
2. A concrete, empirically grounded guide to **agentic software engineering** — turning those exact Part I artefacts into an agent's context, constraints, and tests (**Part II**, Chapter 9), then designing harnesses, safe loops, code-review practices, outcome metrics, and a 30-day adoption plan (**Part III**, Chapters 10–13).

Every code example in the book is **Python 3.12+** using `uv`, FastAPI, `ruff`, `mypy`, `pytest`, and GitHub Actions deploying to Vercel. The running example — the **Event Sign-up & Waitlist Service** (`examples/waitlist-app/`) — evolves across tagged Git milestones (`ch03` through `ch09`), and its key snippets are pulled live into the manuscript during build so prose and code never drift apart.

---

## Credits, Licence and Attribution Notice

### Adaptation Statement (CC BY-SA 4.0 §3(a))

This book condenses, edits, reorganises, and adapts material from:

- **Base work:** *Software Engineering: Standing on the Shoulders of Giants* (`open-swe-book`)
- **Authors:** Thomas Hastings and contributors
- **Original copyright:** © 2026 Thomas Hastings
- **Edition / pinned commit:** `1.0b16`, commit `a16935d` (`a16935d947e060fd1794c579c6ee6003454e7470`)
- **Source:** https://www.swebook.org · https://github.com/tghastings/open-swe-book
- **Original licences:** CC BY-SA 4.0 (prose and figures) / MIT Licence (code)

**Changes made:** The base textbook (roughly 150,000 words) was condensed to ~66,000 words in unified UK English practitioner prose, non-Python code tabs and university course plans were removed, Part I chapters were re-anchored around a single Python/FastAPI running example, Chapters 4–6 gained Mermaid C4/UML, ADRs, and Python `Protocol` design patterns, Chapter 7 gained a condensed AppSec baseline and contract-testing focus, Chapter 8 replaced generic deployment prose with GitHub Actions → Vercel, Chapter 9 and Appendices A–B were written as a new bridge and practitioner toolkit, and Part III (Chapters 10–13) synthesises agentic engineering concepts alongside primary empirical research. A full chapter-level provenance table lives in `NOTICE.md` at the repository root.

### Non-Endorsement Disclaimer

This is an independent adaptation. **Thomas Hastings** and the original contributors to *Software Engineering: Standing on the Shoulders of Giants* have **not** reviewed, endorsed, sponsored, or approved this edition or its companion repository.

### Dual-Licence Boundary & DRM-Free Guarantee

- **Prose, figures, Mermaid diagrams, cover art, and adapted templates (including Appendix B Template B.4):** Released under the **Creative Commons Attribution-ShareAlike 4.0 International Licence (CC BY-SA 4.0)**.
  - Summary: https://creativecommons.org/licenses/by-sa/4.0/
  - Legal code: https://creativecommons.org/licenses/by-sa/4.0/legalcode
- **No DRM / TPM (CC BY-SA 4.0 §2(a)(4)):** All official HTML, EPUB, and PDF editions are distributed completely **DRM-free**, without technical protection measures or platform exclusivity clauses that restrict recipients' rights to copy, redistribute, sell, or adapt the work under the same licence.
- **Companion code (`examples/waitlist-app/`):** Separately licensed under the **MIT Licence** (see `examples/waitlist-app/LICENSE`).

### Secondary Reference & Primary Citation Policy

Chapters 10–13 draw conceptually on:

- Addy Osmani, Shubham Saboo, and Sokratis Kartakis, *The New SDLC with Vibe Coding* (Google, May 2026).

No figures, tables, section outlines, or extended passages are reproduced from that whitepaper. Concepts are summarised in original prose with attribution, and all empirical measurements cited in this book are traced directly to their primary studies (listed in full in **Appendix C**).

---

*Built with `mdbook`, `@mermaid-js/mermaid-cli`, `pandoc`, and `tectonic` / XeLaTeX from a single version-controlled source tree. Found a typo, dead link, or stale snapshot? Open an issue or pull request in the companion repository.*
