# ADR 0001 — Repository and Adapter for Vercel Serverless Persistence

- **Status:** Accepted
- **Date:** 2026-12-20
- **Milestone:** `ch04`

## Context

The running example deploys as a FastAPI application on Vercel Python serverless functions. Serverless function filesystems are ephemeral and may run across multiple concurrent instances, so writing a local SQLite file in production loses data between cold starts and causes split-brain state.

At the same time, readers running the example locally and CI jobs should be able to execute all tests quickly without provisioning an external database server.

## Decision

Introduce an `EventRepository` `Protocol` port in `src/waitlist_app/ports/repositories.py` and keep all persistence behind it:

1. `InMemoryEventRepository` — default for fast unit tests and zero-setup local experiments.
2. `SQLiteEventRepository` — stdlib `sqlite3` adapter for local persistence and SQL contract verification.
3. `PostgresEventRepository` — production adapter for managed Postgres (e.g., Neon) bound via `DATABASE_URL` when `STORAGE_BACKEND=postgres`.

A single factory (`create_waitlist_service()`) selects the adapter from environment variables.

## Consequences

- **Positive:** Domain and service logic stay independent of SQL and cloud vendor SDKs; the exact same repository contract test suite verifies `InMemory` and `SQLite` (and can run against Postgres in staging).
- **Positive:** Coding agents modifying features later cannot bypass the persistence seam if `AGENTS.md` enforces "data access only via `EventRepository`".
- **Trade-off:** Slightly more upfront interface code than calling SQLite directly inside route handlers.
- **Note:** `psycopg` is declared as an optional extra (`postgres`) so local test runs stay lightweight.
