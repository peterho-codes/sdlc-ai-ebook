# Instructor Pack — *From Blueprints to Agents*

Accreditation-ready course specifications, Student Learning Time (SLT) tables, assessment briefs, rubrics, and an unassisted viva question bank built around ***From Blueprints to Agents — The SDLC You Know, and the One That's Here*** (`v1.3.0`, CC BY-SA 4.0) by **Peter Ho (`@peterho-codes`)** and its MIT-licensed companion repository (`examples/waitlist-app/`).

This pack was written from **18 years of higher-education teaching** across Software Engineering, Database Design, and Systems Analysis and Design — before transitioning to data science — specifically for fellow lecturers whose students may never have drawn a DFD or UML diagram or studied Software Design Patterns, and who now need to pair classic modelling discipline with accountable use of AI coding agents.

---

## Contents of This Pack

| Document | Target Framework | Credit & Duration |
|---|---|---|
| [`mqa-table4-course-information.md`](mqa-table4-course-information.md) | **Malaysia — MQA COPPA 2.0 Table 4** (Course Information Form, MQF 2.0 clusters) | **4 MQA Credits** (`160.0` SLT hrs · 14 weeks + finals) |
| [`uk-module-specification.md`](uk-module-specification.md) | **United Kingdom — FHEQ Level 6 / SCQF Level 10** (QAA Computing 2022 · BCS CITP/CEng) | **15 UK CATS / 7.5 ECTS** (`150.0` study hrs · 12 weeks + assessment) |
| [`abet-course-syllabus.md`](abet-course-syllabus.md) | **US / International — ABET CAC & EAC** (Appendix A Syllabus + Criterion 4 CQI Plan) | **3 Semester Credits** (14 weeks + Finals Week · ~135–150 hrs) |
| [`assessment-briefs-and-viva-bank.md`](assessment-briefs-and-viva-bank.md) | **Operational Teaching Kit** (A1–A4 briefs, 4-band rubric, AI policy, 15 viva questions) | Shared across all three frameworks (**70% Continuous / 30% Final**) |

---

## Quick Comparison Across Frameworks

| Dimension | MQA (Malaysia) | UK (QAA / BCS) | ABET (US / International) |
|---|---|---|---|
| **Course Code** | `SE-301` *(PG uplift: `SE-501`)* | `COMP3040` *(Level 6)* | `CS 410` / `SE 410` |
| **Qualification Level** | MQF Level 6 *(or Level 7)* | FHEQ Level 6 / SCQF Level 10 | Upper-Division Undergraduate |
| **Credit / Workload** | 4 credits · **160.0 SLT hrs** | 15 CATS / 7.5 ECTS · **150.0 hrs** | 3 semester credits · 4 contact hrs/wk |
| **Teaching Term** | 14 weeks + finals | 12 weeks + assessment period | 14 weeks + Finals Week |
| **Assessment Split** | 70% Continuous / 30% Final | 70% Coursework / 30% Exam & Viva | 70% Continuous / 30% Final |
| **Pass Threshold** | 50% *(+ A4 hurdle ≥ 50%)* | 40% Honours *(+ A4 hurdle ≥ 40%)* | 60% / C *(or local programme policy)* |
| **Outcome Standard** | MQF 2.0 Clusters (`C1–C5`) | QAA 2022 + BCS CITP/CEng | CAC SO 1–6 & EAC SO 1–7 |

*All three specifications share the identical four Course Learning Outcomes (CLOs 1–4) and the same four assessments (`A1: 20%`, `A2: 20%`, `A3: 30%`, `A4: 30% = 10% live viva + 20% 90-min closed-book scenario exam`), so faculty running joint, dual-degree, or cross-border programmes maintain one teaching delivery and one rubric.*

---

## Adopting the Textbook & Companion Repository

1. **Distribute the OER textbook (`v1.3.0`):** Download the DRM-free EPUB, PDF, and cover from [GitHub Releases](https://github.com/peterho-codes/sdlc-ai-ebook/releases/latest) — or link students straight to the free online HTML edition at https://peterho-codes.github.io/sdlc-ai-ebook/ (or host it on your LMS). Zero student textbook fees apply under **CC BY-SA 4.0**.
2. **Fork or mirror the companion repository:** Students inspect the progressive Git tags in `examples/waitlist-app/`:
   - `ch03`: Use-case & NFR specification (`docs/specs/`)
   - `ch04`: Context/C4 Mermaid diagrams & ADRs 0001–0002 (`docs/diagrams/`, `docs/adr/`)
   - `ch05`: UML class, state, and sequence Mermaid diagrams
   - `ch06`: Python `typing.Protocol` seams (`Repository`, `Strategy`, `Observer`, `Adapter`, `Factory`)
   - `ch07`: `ruff`, strict `mypy`, contract tests, AppSec baseline
   - `ch08`: GitHub Actions CI, characterisation test (`tests/test_characterisation.py`), Vercel adapter notes
   - `ch09`: `AGENTS.md`, `scripts/check_drift.py`, agentic feature PR (`feat/vip-priority-webhooks`)
3. **Verify your teaching machine before Week 1:**

```bash
uv sync --directory examples/waitlist-app --all-groups
python scripts/check_drift.py
python scripts/verify_book.py
uv run --directory examples/waitlist-app ruff check .
uv run --directory examples/waitlist-app mypy src tests
uv run --directory examples/waitlist-app pytest -q
```

Expected baseline: `check_drift.py` passed, `verify_book.py` passed, `ruff` clean, `mypy` clean (`25` source files), `pytest` `90 passed`.

4. **Run the companion API locally (no hosted demo required):** We intentionally do not rely on a shared public deployment for classroom labs — have students launch the FastAPI service locally (defaults to `STORAGE_BACKEND=memory` and console logging, with zero cloud bills or external accounts):

```bash
uv run --directory examples/waitlist-app uvicorn waitlist_app.api.app:app --reload
# Interactive Swagger UI: http://127.0.0.1:8000/docs
# Health check:           http://127.0.0.1:8000/health
```

Default dev keys for local labs only are `ORGANISER_API_KEY=dev-organiser-key` and `ATTENDEE_API_KEY=dev-attendee-key`. If your institution deploys a shared sandbox internally, always override both with random secrets.

---

## Equitable Lab Setup (No Paid LLM API Required)

Not every student has access to paid coding-agent subscriptions. Use one of three supported setups for **A2** and **A3**:

1. **Institution-provisioned sandbox:** Campus-hosted coding CLI or API budget capped per student.
2. **Open-weight / free-tier local model:** Run a local/free coding assistant strictly inside a dedicated Git worktree with `examples/waitlist-app/AGENTS.md` and offline tests.
3. **Evaluator-only alternative (zero API cost):** Supply two anonymised, instructor-generated agent PR diffs (one containing a deliberate client-default flaw such as automatic HTTP redirects on outbound webhooks, plus an overstated test-count summary). Students perform the complete independent evaluation, security audit, and telemetry verification against real `pytest` / `git diff --stat` output.

All labs and automated tests run completely offline using `InMemoryEventRepository` and `SQLiteEventRepository(":memory:")` — no paid cloud database or hosting account is required to pass the course.

---

## Annual Continuous Quality Improvement (CQI) & Durability Review

Before each academic year, the course coordinator completes a 30-minute maintenance pass:

- [ ] Review every dated `> **Snapshot (YYYY-MM):**` sidebar in *From Blueprints to Agents* and refresh any volatile tool flags or cloud platform syntax.
- [ ] Run `uv run --directory examples/waitlist-app pytest -q` and `python scripts/check_drift.py` against the pinned `uv.lock` and current Python 3.12+ patch release.
- [ ] Rotate at least 5 questions in [`assessment-briefs-and-viva-bank.md`](assessment-briefs-and-viva-bank.md) and refresh the A2/A3 feature brief to deter solution sharing.
- [ ] Archive anonymised CLO attainment tables (target KPIs specified in each jurisdiction document) and document one "closing-the-loop" curriculum action for the accreditation panel.

---

## Licences

- **Instructor Pack documents (`docs/instructor-pack/*.md`):** **CC BY-SA 4.0** — universities may freely adopt, adapt, translate, and redistribute these specifications with attribution to *From Blueprints to Agents* (`v1.3.0`, Peter Ho `@peterho-codes`, adapted from `open-swe-book`, `© 2026 Thomas Hastings`).
- **Companion code (`examples/waitlist-app/`):** **MIT Licence**.
