# Event Sign-up & Waitlist Service

Companion FastAPI application for *From Blueprints to Agents — The SDLC You Know, and the One That's Here*.

This code repository is licensed under the **MIT Licence** (see [`LICENSE`](LICENSE)). Ebook prose and diagrams are separately licensed under **CC BY-SA 4.0** (see root `LICENSE-PROSE.md`).

## Quick Start (Local)

```bash
cd examples/waitlist-app
uv sync --all-groups
uv run ruff check .
uv run mypy src tests
uv run pytest -v
```

Run locally with `uvicorn`:

```bash
uv run uvicorn waitlist_app.api.app:app --reload
```

## Storage Backends (Environment Variables)

Vercel Python serverless functions have an ephemeral filesystem. Local development and CI use `memory` or `sqlite`; production binds a managed Postgres adapter via `DATABASE_URL`.

| Variable | Default | Purpose |
|---|---|---|
| `STORAGE_BACKEND` | `memory` | `memory`, `sqlite`, or `postgres` |
| `SQLITE_PATH` | `waitlist.sqlite3` | File path when `STORAGE_BACKEND=sqlite` |
| `DATABASE_URL` | *(unset)* | Postgres DSN when `STORAGE_BACKEND=postgres` (install with `uv sync --extra postgres`) |
| `ORGANISER_API_KEY` | `dev-organiser-key` | API key for organiser endpoints (`X-API-Key`) |
| `ATTENDEE_API_KEY` | `dev-attendee-key` | API key for attendee endpoints (`X-API-Key`) |

## Vercel Deployment

The entrypoint lives at `api/index.py` with routing declared in `vercel.json`. Before deploying to production:

1. Link the `examples/waitlist-app` directory to a Vercel project.
2. Set `STORAGE_BACKEND=postgres`, `DATABASE_URL`, `ORGANISER_API_KEY`, and `ATTENDEE_API_KEY` as encrypted environment variables.
3. Ensure the `postgres` extra (`psycopg[binary]`) is installed in the deployment environment.

## Progressive Git Tags

| Tag | Chapter Milestone |
|---|---|
| `ch03` | Requirements, user stories, MoSCoW, use cases, NFRs |
| `ch04` | Context diagram, C4 L2 container diagram, ADRs |
| `ch05` | UML state, sequence, and class diagrams in Mermaid |
| `ch06` | Python FastAPI service with Repository, Adapter, Strategy, Observer, Factory |
| `ch07` | Unit, boundary, contract, acceptance, API, and AppSec tests |
| `ch08` | Vercel entrypoint, routing, and characterisation tests |
