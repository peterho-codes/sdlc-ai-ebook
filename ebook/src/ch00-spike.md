# Ch 00 — Build Spike

This temporary smoke-test chapter validates the end-to-end publishing pipeline: UK English prose, pre-rendered Mermaid diagrams, and live Python includes from `examples/waitlist-app/`.

## System context diagram

The single-source diagram lives in `diagrams/context.mmd` (mirrored identically in `examples/waitlist-app/docs/diagrams/context.mmd`). In HTML and EPUB builds it is rendered via `mmdc` to SVG; in LaTeX PDF builds it maps to vector PDF.

![System Context](../../diagrams/rendered/context.svg)

## Live Python include

The repository port below is included straight from the running example so code snippets cannot drift out of date:

```python
{{#include ../../examples/waitlist-app/src/waitlist_app/ports/repositories.py:event_repository_port}}
```

> **Agent Bridge:** Every boundary you declare in a Mermaid diagram and every `Protocol` you define in Python becomes an enforceable guardrail for coding agents in Part II and Part III.
