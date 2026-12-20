# Editorial Style Guide

## 1. Language & Voice
- **UK English throughout:** `modelling`, `summarise`, `licence` (noun) / `license` (verb), `authorisation`, `characterisation`, `prioritise`, `organise`, `behaviour`, `colour`, `defence`, `catalogue`, `finalise`.
- **Unified practitioner voice:** Active, direct, concrete. Assume the reader already writes code and ships software. Cut academic throat-clearing and textbook exercises; every paragraph should help a working developer, analyst, or tech lead make a decision.

## 2. Standard Chapter Anatomy
1. **Practitioner hook** — a real failure mode or trade-off in 1–2 paragraphs.
2. **Core concepts** — concise, high-signal, Python-first where code applies.
3. **Running-example milestone** — link to the matching `examples/waitlist-app/` tag (`ch03`–`ch12`) and pull code live via `{{#include ...}}`.
4. **3–5 "Try this" boxes** — short, work-ready actions taking 10–20 minutes on the reader's own repo.
5. **Agent Bridge box** *(Part I only)* — one tight paragraph linking the chapter's artifact to Part II/III reuse.

## 3. Durability Rule
- Keep timeless engineering principles, patterns, and failure modes in the main prose.
- Isolate volatile details (specific model names, CLI flags, fast-changing Vercel/MCP syntax) into dated sidebars (`> **Snapshot (YYYY-MM):** ...`) or the companion repo so the prose ages cleanly.

## 4. Citation Rule
- Trace empirical claims (METR productivity studies, DORA metrics, security benchmarks) back to **primary studies**. Do not cite empirical numbers second-hand through summary whitepapers.
- Never reproduce figures, tables, section outlines, or long quotes from *The New SDLC with Vibe Coding* (2026).

## 5. Diagrams & Code Hygiene
- Single-source Mermaid files live in `diagrams/*.mmd` and are mirrored identically in `examples/waitlist-app/docs/diagrams/*.mmd` (checked by `scripts/verify_book.py`).
- Reference pre-rendered SVG/PDF files in chapters rather than relying on runtime JavaScript rendering.
- All Python snippets included in the book must live in `examples/waitlist-app/` and pass `ruff`, `mypy`, and `pytest` in CI.
