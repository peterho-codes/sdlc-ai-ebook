# AGENTS.md — `sldc-ai-ebook` Workspace Rules

Repository-wide rules for *From Blueprints to Agents — The SDLC You Know, and the One That's Here*. For backend code under `examples/waitlist-app/`, the nested `examples/waitlist-app/AGENTS.md` also applies.

## 1. Repository & Licence Boundaries
- **Book prose, figures, diagrams, adapted templates:** **CC BY-SA 4.0** (DRM-free; see `LICENSE-PROSE.md` and `NOTICE.md`). Keep `NOTICE.md` aligned to `open-swe-book` 1.0b16 commit `a16935d`.
- **Companion code (`examples/waitlist-app/`):** **MIT Licence** (`examples/waitlist-app/LICENSE`).
- **Secondary references:** Never reproduce figures, tables, section outlines, or extended passages from Osmani, Saboo & Kartakis, *The New SDLC with Vibe Coding* (May 2026). Summarise concepts in original prose and cite **primary empirical studies** directly.
- **Keep diagrams single-source:** Canonical `.mmd` files live in `diagrams/` and are mirrored byte-for-byte in `examples/waitlist-app/docs/diagrams/`.

## 2. Editorial & UK English Rules
- Follow `STYLE_GUIDE.md` strictly on all ebook chapters under `ebook/src/`.
- **UK English throughout:** `modelling`, `summarise`, `licence` (noun) / `license` (verb), `authorisation`, `characterisation`, `prioritise`, `organise`, `behaviour`, `colour`, `defence`, `artefact`, `parametrised`.
- **Unified practitioner voice:** Active, direct, concrete — no academic padding.
- **Durability rule:** Isolate volatile tool names, CLI flags, and vendor config syntax inside dated sidebars (`> **Snapshot (YYYY-MM):** ...`).
- **Chapter audit:** After drafting or editing any chapter, run a word-count check against `PLAN.md` targets and a regex scan for common US spellings.

## 3. Book Build Pipeline Gotchas (`scripts/build_book.py`)
- Always build editions via `python scripts/build_book.py` (supports `--formats html,epub,pdf`). It runs `verify_book.py`, renders `diagrams/*.mmd` to SVG/PDF inside gitignored `ebook/src/assets/diagrams/`, expands `{{#include ...}}` anchors for Pandoc, and rewrites `.svg` → `.pdf` for LaTeX.
- **Portable Windows toolchain:** Installed in `.tools/` (gitignored) via `scripts/setup_local_tools.ps1` (includes `mdbook`, `pandoc`, `tectonic`, `@mermaid-js/mermaid-cli`, and `puppeteer browsers install chrome-headless-shell`).
- **Mermaid CLI flags:** Current `mmdc` fits PDFs by default — do **not** pass `--pdfFit` or `-f`. On Linux CI (Ubuntu 24.04 AppArmor), pass `MMDC_PUPPETEER_CONFIG=.github/puppeteer-config.json`.
- **Windows PDF engine:** Keep the two-step `pandoc --standalone -o .tex` → `tectonic` call with `TECTONIC_CACHE_DIR=.tools/tectonic-cache`. Direct `pandoc --pdf-engine=tectonic` hits a Windows stdin pipe `os error 5` quirk between Pandoc 3.6 and Tectonic 0.17.
- **LaTeX preamble (`latex/preamble.tex`):** Do **not** add `\usepackage[british]{babel}` — Pandoc's `--metadata lang=en-GB` already loads `babel` and causes an option clash.

## 4. Vercel Monorepo FastAPI Gotchas (`sdlc-waitlist-app`)
- Vercel project `sdlc-waitlist-app` is connected to `peterho-codes/sdlc-ai-ebook` with **`Root Directory = examples/waitlist-app`**.
- Do **not** add a root `pyproject.toml` with `[tool.vercel] entrypoint = "examples.waitlist-app..."` — `uv.lock` lives inside `examples/waitlist-app/` and the hyphenated folder name is not a valid Python module path.
- Keep `examples/waitlist-app/vercel.json` free of catch-all `rewrites` to `/api/index`; Vercel's native FastAPI preset routes directly, whereas catch-all rewrites rewrite the path to `/api/index` and return `404`.
- Keep `examples/waitlist-app/.python-version` (`3.12`) and the `src/` `sys.path` bootstrap in `examples/waitlist-app/api/index.py`.
- Trigger production updates via Git pushes to `main` or `vercel redeploy` — do **not** run `vercel deploy --cwd examples/waitlist-app` while `rootDirectory` is `examples/waitlist-app`.

## 5. Agentic Verification Discipline
- **Inspect HTTP client defaults in security review:** Offline fake-transport tests can hide unsafe client defaults (e.g., `urllib.request.urlopen()` following HTTP 3xx redirects into internal/metadata IPs). Explicitly disable automatic redirects on outbound requests and test that handler directly.
- **Verify all claims against tool output:** Never trust subagent self-reported counts, line totals, or "all checks passed" prose — re-verify from `pytest`, `git diff --stat`, `ruff`, `mypy`, `check_drift.py`, and `verify_book.py`.
- **Keep guarded files intact:** Do not weaken `tests/test_characterisation.py` or bypass `Protocol` seams to make a feature pass.

## 6. Repo-Wide Verification Commands
```bash
python scripts/check_drift.py
python scripts/verify_book.py
uv run --directory examples/waitlist-app ruff check .
uv run --directory examples/waitlist-app mypy src tests
uv run --directory examples/waitlist-app pytest -q
```
