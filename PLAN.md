# Ebook Adaptation Plan

**Working title:** *From Blueprints to Agents — The SDLC You Know, and the One That's Here*
**Base text:** *Software Engineering: Standing on the Shoulders of Giants* (`open-swe-book`, 1.0b16, commit `a16935d`), CC BY-SA 4.0 prose / MIT code.
**Reader:** working developers, analysts, and tech leads, not undergrads. They know how to code and want the SDLC basics without padding, plus a clear path into AI-agent development.
**Target length:** 60–75k words (planned budget: **67.0k**, down from about 150k in the base text).
**Code & deployment stack:** Python 3.12+ only — `uv`, FastAPI, `ruff`, `mypy`, `pytest`, GitHub Actions → Vercel.
*Vercel serverless persistence:* Vercel Python functions have an ephemeral filesystem, so local dev and CI use `InMemory` / `SQLite` repositories while Vercel production binds a managed Postgres/libSQL adapter (e.g., Neon or Turso) via environment variable. That deployment constraint directly demonstrates the Ch 6 `Repository` and `Adapter` patterns.

---

## Spine

Every artifact you learn in Part I is reused in Part III. A context diagram, a sequence diagram, and a pattern choice get drawn once, then become the agent's context, its constraints, and its tests. The bridge is Part II.

### Artifact continuity matrix

| Part I chapter | Artifact created | Repo path | Part II / III reuse |
|---|---|---|---|
| Ch 3 | Use cases, MoSCoW, NFRs | `docs/specs/<feature>.md` | Agent task specs & acceptance-test oracle (Ch 9, 12) |
| Ch 4 | Context + C4 L1–2 + lightweight ADRs | `docs/diagrams/context.mmd`, `docs/adr/` | `AGENTS.md` system boundaries & architectural invariants (Ch 9, 11) |
| Ch 5 | Class, sequence, and state UML in Mermaid | `docs/diagrams/*.mmd` | Machine-readable domain model & concurrency/state constraints (Ch 9, 12) |
| Ch 6 | Patterns (Repository, Strategy, Observer, Adapter, Factory) | `AGENTS.md` rules & Python interfaces (`src/`) | Agent guardrails & seam boundaries (Ch 9, 11) |
| Ch 7 | Tests, `ruff`, `mypy`, AppSec baseline | `tests/`, `pyproject.toml` | Harness verification gates & agent-proof eval checks (Ch 11, 12) |
| Ch 8 | PR flow, CI/CD, characterisation tests | `.github/workflows/`, Vercel config | Sandboxed PR loop, automated review gates, legacy refactoring harness (Ch 11, 12) |

---

## Running example

**Committed app:** **Event Sign-up & Waitlist Service**

Why it earns its place in every chapter:
- **State machine (Ch 5):** natural lifecycle (`Draft → Open → Full → Waitlisted → Promoted → Cancelled`).
- **Concurrency (Ch 5):** real race conditions around last-seat sign-up and waitlist promotion sequence diagrams.
- **Patterns (Ch 6):** authentic justifications for `Repository` (SQLite locally vs. Postgres on Vercel), `Strategy` (FIFO vs. priority promotion), `Observer` (notifications), `Adapter` (email/webhook delivery), and `Factory` (wiring).
- **Quality & security (Ch 7):** concrete edge cases for double-booking, idempotency, input validation, and authorisation.

The app is woven progressively across chapters via tagged git milestones (`ch03`–`ch12`). Appendix A provides the complete architectural walkthrough plus a side-by-side human-vs-agent build diff and post-mortem.

---

## Table of contents

Key: **[A]** adapted from the base book (condense and edit) · **[N]** new writing · **[G]** new writing that draws on Osmani, Saboo & Kartakis, *The New SDLC with Vibe Coding* (Google, May 2026). Summarise it in your own words, cite it, and reproduce no figures, tables, or long passages.

### Part I — The Traditional SDLC *(31.5k words · 47%)*

| # | Chapter | Source | Target | Keep | Cut / change |
|---|---|---|---|---|---|
| 1 | Why Software Engineering | [A] Ch 1 | 2.5k | 1.1, 1.3, 1.4, 1.5 | Shorten 1.6 ethics to one case study (Therac-25); add a brief reader-path guide (developer vs. analyst vs. tech lead) |
| 2 | Process Models: Waterfall, V, Agile | [A] Ch 2 | 3.5k | 2.1, 2.2 (Scrum), 2.3.1–2.3.2, 2.4, 2.5 | Drop Spiral and Shape Up; add a one-page "which model when" table |
| 3 | Requirements: Stories, Use Cases, Priorities | [A] Ch 3 + 5 + 4.4 | 4.5k | 3.1, 3.4, 3.4.4 tracing; 5.1–5.4; MoSCoW (4.4.1) | Drop estimation (COCOMO, Delphi), Kano, and storyboards; **add Non-Functional Requirements (NFRs)** (latency, idempotency, auditability, authz) as explicit constraints agents otherwise violate |
| 4 | **System Context and Architecture Views** | [N] + [A] Ch 6 | 4.0k | 6.1, 6.4 (4+1), 6.5 | **New:** context diagram, block diagram, C4 levels 1–2 in Mermaid, **plus lightweight Architecture Decision Records (ADRs)** |
| 5 | **Modelling with UML** | [A] 6.3 + [N] | 4.0k | Class diagrams (6.3) | **New:** sequence and state diagrams in Mermaid (waitlist concurrency & lifecycle flows) so they live in the repo |
| 6 | **Design Patterns** | [A] Ch 7 + [N] | 4.5k | Layered, Observer, MVC, Client-Server, REST (7.1–7.3, 7.5) | **New:** Strategy, Factory, Repository, and Adapter in Python; drop dataflow and product lines |
| 7 | Quality: Reviews, Static Checks, Testing & Security Baseline | [A] Ch 9 + 10 + 11 summary | 4.5k | Unit/integration levels, test pyramid, equivalence and boundary values; `ruff` / `mypy`; 2-page AppSec baseline (OWASP, input validation, authz, secrets) | Drop MC/DC, combinatorial testing, and control-flow graphs (further reading); **add contract/property assertions as executable specs** |
| 8 | Git, Delivery and Maintenance | [A] Ch 8 + 14 + 15 | 4.0k | Trunk/branch + atomic PR flow, CI (`ruff`/`mypy`/`pytest`), characterisation tests, small-step refactoring | Replace generic deploy examples with GitHub Actions → Vercel (serverless DB adapter); cut basic coding-style prose from base Ch 8 |

### Part II — The Bridge *(5.5k words · 8%)*

| # | Chapter | Source | Target | Content |
|---|---|---|---|---|
| 9 | **Your Diagrams Are the Agent's Context** | [N] + [A] 13.5–13.6 | 5.5k | Context diagram → `AGENTS.md` scope; ADRs → architectural rules; UML → `.mmd` in `docs/`; patterns → enforceable constraints ("data access only via Repository"); use cases + NFRs → acceptance tests; spec-driven development; **spec and diagram drift prevention** |

### Part III — The New SDLC *(23.0k words · 34%)*

| # | Chapter | Source | Target | Content |
|---|---|---|---|---|
| 10 | From Vibe Coding to Agentic Engineering | [G] + [A] 13.1 | 5.0k | Ladder of assistance, the vibe-coding/agentic spectrum, shift from translation to intent, the productivity paradox (METR + primary empirical studies) |
| 11 | The Harness and the Factory Model | [G] + [A] 13.7 | 6.5k | Agent = model + harness; rules, tools/MCP, sandboxes, hooks, observability; loop engineering (git worktrees, generator/evaluator separation); **agent-proof test suites** (preventing test weakening/tampering via hooks and CI); **agent security & governance** (prompt injection, least-privilege sandboxing, secret isolation, egress control, human approval gates, comprehension debt) |
| 12 | The SDLC, Phase by Phase, with Agents | [G] + [A] 13.2–13.3 | 6.5k | Organised as **5 operational loops** mapped back to Part I rather than an 8-phase laundry list: (1) Requirements/Spec [Ch 3], (2) Design/Architecture [Ch 4–6], (3) Implementation & Code Review [Ch 6–8: conductor vs. orchestrator, the 80% problem, AI-specific review failure modes], (4) Verification & Security [Ch 7: empirical quality/security evidence], (5) Delivery & Legacy Evolution [Ch 8: characterisation tests with agents] |
| 13 | Economics, Measurement and Where to Start | [G] + [A] 13.4 + 13.8 | 5.0k | **Outcome Engineering (`13.4`)** for anti-Goodhart team metrics (covers the gap left by cutting base Ch 12); CapEx/OpEx crossover of vibe coding vs. agentic engineering; context as a cost lever; model routing; principles for the AI-augmented engineer (`13.8`); 30-day adoption plan (including regulated-environment governance considerations) |

### Appendices *(7.0k words · 10%)*

- **A. The Running Example, Built Twice** [N] *(4.0k)*. Complete walkthrough of the Event Sign-up & Waitlist Service (Python/FastAPI, Vercel), milestone tags (`ch03`–`ch12`), human-vs-agent feature diff, real failure modes encountered, and token/time log.
- **B. Templates** [N + A] *(2.0k)*. `AGENTS.md` starter, lightweight ADR template, context/sequence/state `.mmd` templates, use-case + NFR template (adapted from 5.3.1), human and AI-PR review checklist.
- **C. Further Reading** [A] *(1.0k)*. Merged and pruned "Open Resources" lists plus primary empirical studies cited in Part III.

### Word-count budget summary

| Section | Words | Share |
|---|---|---|
| Part I — The Traditional SDLC (Ch 1–8) | 31.5k | 47% |
| Part II — The Bridge (Ch 9) | 5.5k | 8% |
| Part III — The New SDLC (Ch 10–13) | 23.0k | 34% |
| Appendices (A–C) | 7.0k | 10% |
| **Total** | **67.0k** | **100%** *(target: 60–75k)* |

### Cut from the base book

Ch 4 estimation (apart from MoSCoW), Ch 11 security (split into Ch 7's 2-page AppSec baseline and Ch 11's agentic security section), Ch 12 metrics (replaced by Ch 13's Outcome Engineering from `13.4`), Appendix A team project and course plans, per-chapter exercise sets (replaced with 3–5 practitioner "Try this" boxes per chapter), and non-Python code tabs.

---

## Editorial and durability guardrails

- **Unified practitioner voice & UK English:** Lock spelling to UK English (`modelling`, `summarise`, `licence`, `authorisation`, `characterisation`). Rewrite adapted Part I prose in active practitioner voice so Part I and Part III read as one book rather than a textbook stapled to a playbook.
- **Standard chapter anatomy:** Practitioner hook → core concepts → running-example milestone → 3–5 "Try this" boxes → *(in Part I)* a 1-paragraph **"Agent Bridge"** box linking the chapter's artifact to Part II/III.
- **Durability rule:** Teach timeless patterns in prose; isolate volatile specifics (model names, CLI flags, Vercel/MCP syntax) into dated sidebars or the companion repo.
- **Primary-source citation rule:** Trace empirical claims (METR, DORA, security benchmarks) back to primary studies rather than citing second-hand through the Google whitepaper.

---

## Licensing and compliance checklist

- [x] Start **employer outside-work and publication rules** clearance in **Step 0** (do not wait until release), especially for a paid edition. *(Sorted.)*
- [x] Release the whole ebook (prose, figures, diagrams, and adapted templates such as 5.3.1) under **CC BY-SA 4.0**. Selling is allowed; buyers can legally re-share. *(Verified in `LICENSE-PROSE.md` and `ebook/src/00-front-matter.md`.)*
- [x] **No DRM / TPM (CC BY-SA 4.0 §2(a)(4)):** Disable DRM on all EPUB/PDF storefronts (Leanpub, Gumroad, KDP) and avoid exclusivity clauses (e.g., KDP Select) that conflict with open CC BY-SA distribution. *(Release workflow and front matter explicitly commit to DRM-free editions.)*
- [x] **Attribution & non-endorsement (CC BY-SA 4.0 §3(a)):** Credit page must include title, author (Thomas Hastings and contributors), original copyright notice, link to https://www.swebook.org and pinned commit `a16935d`, CC BY-SA 4.0 licence URI, non-endorsement disclaimer, and a statement that the text was condensed and adapted with new chapters added. Maintain a chapter-level adaptation/provenance table in `NOTICE.md`. *(Verified in `00-front-matter.md` and `NOTICE.md`.)*
- [x] **Licence boundary clarity:** Book prose, diagrams, and adapted templates = CC BY-SA 4.0; companion code repo = MIT (keep the MIT notice in the code repo); independent paid add-ons (e.g., video walkthroughs that do not adapt CC BY-SA text) remain outside ShareAlike. *(Documented in `LICENSE-PROSE.md`, `00-front-matter.md`, `NOTICE.md`, and `examples/waitlist-app/LICENSE`.)*
- [x] **Google whitepaper hygiene:** Do not mirror its section outline. Summarise ideas in your own words with citations only, no figures/tables/long quotes, link to the original, and cite primary empirical studies directly. *(Verified across Ch 10–13 and Appendix C.)*
- [x] Commercial value comes from what *you* add: running-example repo, templates, updates, possibly a video walkthrough. *(Companion `examples/waitlist-app/`, live Vercel demo, Appendix A–B templates delivered.)*

---

## Build and verification pipeline

Use a clean standalone `sldc-ai-ebook` repo rather than carrying 150k words of unused chapters in a dirty fork; reference the pinned `open-swe-book` commit `a16935d` for provenance:

```text
sldc-ai-ebook/
├── ebook/                  # mdBook source (book.toml, SUMMARY.md, chapters)
├── diagrams/               # Single-source .mmd files (mirrored/linked into example docs/)
├── examples/waitlist-app/  # Python 3.12+ / uv / FastAPI / Vercel companion repo (MIT)
├── latex/                  # Adapted PDF build config
├── NOTICE.md               # Chapter-level attribution & provenance table
└── PLAN.md
```

- **Mermaid → HTML / EPUB / LaTeX PDF:** Do not rely on runtime JS rendering for print/EPUB. Keep single-source `.mmd` files in `diagrams/` (referenced from `examples/waitlist-app/docs/diagrams/`), pre-render via `@mermaid-js/mermaid-cli` (`mmdc`) to SVG (HTML/EPUB) and vector PDF or 300-DPI PNG (LaTeX). Validate Mermaid C4 vs. styled flowchart legibility during Step 0.
- **Live code inclusion:** Use mdBook `{{#include ...}}` pulling directly from `examples/waitlist-app/` so snippets never rot.
- **CI checks:** On every PR, run `uv run ruff check`, `uv run mypy`, `uv run pytest`, `mmdc` diagram rendering, `mdbook build`, and EPUB/LaTeX PDF generation.

---

## Order of work (with exit gates)

1. **Step 0 — Foundation & build spike.** Complete employer outside-work clearance; scaffold repo layout + `NOTICE.md`; run a 1-chapter build smoke test (mdBook + `mmdc` Mermaid-to-SVG/PDF + `{{#include}}` + EPUB + LaTeX PDF). *Exit gate:* clean local HTML, EPUB, and PDF from one dummy chapter with a Mermaid diagram and included Python snippet.
2. **Step 1 — Running example Part I baseline.** Build `waitlist-app` Part I artifacts (specs, NFRs, `.mmd` diagrams, ADRs, FastAPI app, `ruff`/`mypy`/`pytest`, GitHub Actions → Vercel deploy with Postgres adapter) with tagged commits (`ch03`–`ch08`). *Exit gate:* CI green and live Vercel preview working.
3. **Step 2 — Agentic feature build + Ch 9 (the bridge).** Build a non-trivial feature (e.g., VIP priority waitlist promotion + webhook notifications) with an agent driven strictly by Part I artifacts. Log real diffs, failure modes, and token/time cost. Write Ch 9. *Exit gate:* merged feature PR + raw telemetry log saved for Ch 10–13 and Appendix A.
4. **Step 3 — Part III (Ch 10–13).** Write grounded in Step 2 telemetry and primary empirical studies. *Exit gate:* every empirical claim cites a primary source; volatile tool syntax isolated in sidebars.
5. **Step 4 — Condense & unify Part I (Ch 1–8).** Adapt base chapters within word budgets; rewrite in UK English practitioner voice; add running-example milestones and Agent Bridge boxes. *Exit gate:* total draft within 60–75k words; no dangling references to cut base chapters.
6. **Step 5 — Appendices & spine audit.** Write Appendices A–C. Verify voice consistency, exact artifact/file-path alignment across Parts I–III, and all `{{#include}}` links. *Exit gate:* CI green end-to-end with zero broken includes or missing diagrams.
7. **Step 6 — Front matter, legal audit & release.** Credits page, finalised `NOTICE.md` provenance table, cover, DRM-free EPUB/PDF release builds. *Exit gate:* CC BY-SA 4.0 / MIT / employer compliance checklist 100% ticked.
