# Attribution and Provenance Notice

## Base Text Attribution (CC BY-SA 4.0 §3(a))

Parts of *From Blueprints to Agents — The SDLC You Know, and the One That's Here* are condensed, edited, and adapted from:

- **Title:** *Software Engineering: Standing on the Shoulders of Giants* (`open-swe-book`)
- **Author:** Thomas Hastings and contributors
- **Original Copyright:** © 2026 Thomas Hastings
- **Edition / Commit:** `1.0b16`, commit `a16935d`
- **Source:** https://www.swebook.org · https://github.com/tghastings/open-swe-book
- **Original Licence:** CC BY-SA 4.0 (prose and figures) / MIT (code)

This work is an independent adaptation. Thomas Hastings and the original contributors have **not** endorsed, reviewed, or sponsored this ebook or its companion repository.

All adapted prose, figures, diagrams, and templates in this ebook remain licensed under **CC BY-SA 4.0** (https://creativecommons.org/licenses/by-sa/4.0/legalcode). Companion application code under `examples/waitlist-app/` is licensed under the **MIT Licence** (see `examples/waitlist-app/LICENSE`). Bundled typefaces (`ebook/fonts/`) are **IBM Plex Sans** and **JetBrains Mono**, redistributed under the **SIL Open Font License 1.1** (see `ebook/fonts/OFL-IBMPlex.txt` and `ebook/fonts/OFL-JetBrainsMono.txt`).

## Secondary Reference Policy (Non-Adapted Source)

Chapters marked **[G]** draw conceptually on:

- Addy Osmani, Shubham Saboo, and Sokratis Kartakis, *The New SDLC with Vibe Coding* (Google, May 2026).

No figures, tables, section outlines, or extended passages are reproduced from that whitepaper. Concepts are summarised in original prose with attribution, and empirical claims are traced directly to primary studies whenever cited.

## Chapter-Level Provenance Table

| Chapter / Appendix | Classification | Base Source Mapping | Notes |
|---|---|---|---|
| Front Matter — Title, Credits & Licence (`00-front-matter.md`) | [N] | Original (`CC BY-SA 4.0`) | Attribution, non-endorsement, DRM-free guarantee, dual-licence notice |
| Cover Art (`ebook/cover.png`) | [N] | Original (`CC BY-SA 4.0`) | Minimalist architectural cover |
| Ch 10 Comic (`ebook/images/evolution-of-software-engineer-2026.jpg`) | [N] | Original (`CC BY-SA 4.0`) | *The Evolution of the Software Engineer, circa 2026* illustration by Peter Ho |
| Ch 1 — Why Software Engineering | [A] | `open-swe-book` Ch 1 (1.1, 1.3–1.5; shortened 1.6) | Condensed; Therac-25 ethics case; reader-path guide added |
| Ch 2 — Process Models: Waterfall, V, Agile | [A] | `open-swe-book` Ch 2 (2.1, 2.2, 2.3.1–2.3.2, 2.4, 2.5) | Spiral & Shape Up dropped; decision table added |
| Ch 3 — Requirements: Stories, Use Cases, Priorities | [A] + [N] | `open-swe-book` Ch 3 (3.1, 3.4, 3.4.4), Ch 5 (5.1–5.4), Ch 4 (4.4.1) | COCOMO/Delphi/Kano dropped; NFRs added |
| Ch 4 — System Context and Architecture Views | [N] + [A] | `open-swe-book` Ch 6 (6.1, 6.4, 6.5) | Context, block, C4 L1–2 Mermaid, lightweight ADRs added |
| Ch 5 — Modelling with UML | [A] + [N] | `open-swe-book` Ch 6 (6.3) | Mermaid sequence and state diagrams added |
| Ch 6 — Design Patterns | [A] + [N] | `open-swe-book` Ch 7 (7.1–7.3, 7.5) | Strategy, Factory, Repository, Adapter in Python added |
| Ch 7 — Quality: Reviews, Static Checks, Testing & Security Baseline | [A] + [N] | `open-swe-book` Ch 9, Ch 10, Ch 11 summary | 2-page AppSec baseline & contract assertions added |
| Ch 8 — Git, Delivery and Maintenance | [A] + [N] | `open-swe-book` Ch 8, Ch 14, Ch 15 | Replaced deploy examples with GitHub Actions → Vercel |
| Ch 9 — Your Diagrams Are the Agent's Context | [N] + [A] | `open-swe-book` 13.5–13.6 | Original bridge framework + spec/diagram drift control |
| Ch 10 — From Vibe Coding to Agentic Engineering | [G] + [A] | `open-swe-book` 13.1 + cited studies | Conceptual synthesis in original prose |
| Ch 11 — The Harness and the Factory Model | [G] + [A] | `open-swe-book` 13.7 | Adds agent-proof test suites & agentic security |
| Ch 12 — The SDLC, Phase by Phase, with Agents | [G] + [A] | `open-swe-book` 13.2–13.3 | Reorganised into 5 operational loops |
| Ch 13 — Economics, Measurement and Where to Start | [G] + [A] | `open-swe-book` 13.4, 13.8 | Anti-Goodhart metrics & 30-day adoption plan |
| Appendix A — The Running Example, Built Twice | [N] | Original (`examples/waitlist-app/`) | MIT code, CC BY-SA 4.0 narrative |
| Appendix B — Templates | [N] + [A] | `open-swe-book` 5.3.1 (use-case template) + original | CC BY-SA 4.0 |
| Appendix C — Further Reading | [A] + [N] | `open-swe-book` Open Resources + primary studies | Merged and pruned |
| Appendix D — Glossary | [N] | Original (`CC BY-SA 4.0`) | Concise 30-term reference for students and practitioners |

*Key: **[A]** adapted · **[N]** new writing · **[G]** conceptual reference to Osmani, Saboo & Kartakis (2026) with independent prose and primary citations.*
