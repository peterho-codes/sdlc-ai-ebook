# Appendix B. Templates

These five starter templates are ready to copy into a repository on Monday morning. Each one distils a working artefact from Part I, Part II, and Part III into a compact, version-controlled file that both human engineers and coding agents can read without guesswork. Replace the bracketed placeholders with your service's real names, delete sections that do not apply, and store the resulting files in Git beside the code they govern.

> **Licence and Attribution:** All templates in Appendix B are licensed under **CC BY-SA 4.0** (see `LICENSE-PROSE.md` and `NOTICE.md`). **Template B.4** (Use-Case + NFR Specification Template) is explicitly adapted from section 5.3.1 (*A Template for Use Cases*) of *Software Engineering: Standing on the Shoulders of Giants* (`open-swe-book`, version `1.0b16`, commit `a16935d`) by Thomas Hastings and contributors, extended with this book's non-functional requirements table and traceability matrix.

| Template | Suggested Path | Primary Purpose |
|---|---|---|
| B.1 `AGENTS.md` Starter | `AGENTS.md` (repo root or service root) | Operational rules, invariants, and checks for coding agents |
| B.2 Lightweight ADR | `docs/adr/NNNN-short-title.md` | Immutable record of one architectural trade-off |
| B.3 Mermaid Starters | `docs/diagrams/*.mmd` | Single-source context, state, and sequence diagrams |
| B.4 Use-Case + NFR Spec | `docs/specs/<feature>.md` | Behavioural contract, failure guarantees, NFRs, and traceability |
| B.5 PR Review Checklist | `.github/pull_request_template.md` | Human baseline plus AI-specific failure-mode review |

---

## B.1 `AGENTS.md` Starter Template

Drop this file at the repository root (or inside each service folder in a monorepo). Every line you add competes for context budget with the actual task, so keep the file **under 100 lines**. If a paragraph only explains history, move it to an ADR and link to it. If a rule can be enforced by a linter, type-checker, or test, enforce it there and keep only the command here.

````markdown
# AGENTS.md — [Service Name]

Instructions for coding agents working in `[path/to/service]`.
Keep this file under 100 lines, factual, and aligned with `docs/`.

## Scope and Boundaries

This service [one-sentence summary of core responsibility and runtime].

- **Inbound actors:**
  - **[Actor A]** (`[auth mechanism]`): [permitted actions].
  - **[Actor B]** (`[auth mechanism]`): [permitted actions].
- **Outbound boundaries (see `docs/diagrams/context.mmd`):**
  - **Persistence:** [store(s) for test, local, and production].
  - **External integrations:** [queues, email, webhooks, third-party APIs].
- **Out of scope:** [explicit exclusions, adjacent repos, billing, SSO, etc.].

## Non-Negotiable Invariants

1. **Boundary discipline:** access storage and external APIs only through
   [port/interface names]. Never import drivers or HTTP clients in domain code.
2. **Single composition root:** wire concrete adapters and strategies in
   `[path/to/factory_or_bootstrap]`.
3. **Preserve guarded tests:** never weaken, delete, skip, or rewrite
   `[tests/test_characterisation.py]` to make a change pass.
4. **Zero unapproved runtime dependencies:** prefer the standard library;
   flag any new package before editing dependency manifests.
5. **Security baseline:** validate outbound URLs against SSRF before connecting,
   explicitly disable automatic HTTP redirects on outbound clients, use
   constant-time secret comparison, parametrise all SQL queries, and never
   log tokens, passwords, or API keys.
6. **Keep docs in sync:** when changing state enums, public protocol methods,
   or container boundaries, update the matching `docs/diagrams/*.mmd` files
   in the same pull request.

## Repository Map

- `docs/specs/` — feature specifications, use cases, NFRs, and traceability
- `docs/adr/` — accepted and superseded architectural decision records
- `docs/diagrams/` — canonical Mermaid `.mmd` sources (context, state, sequence)
- `src/[package]/domain/` — pure models, state enums, and policy strategies
- `src/[package]/ports/` — interface contracts (`Protocol` / trait / interface)
- `src/[package]/adapters/` — storage, messaging, and HTTP implementations
- `tests/` — unit, contract, characterisation, and API security tests

## Verification Commands

Run every command below and quote the real output before declaring work done:

```bash
[lint command, e.g. uv run ruff check .]
[type-check command, e.g. uv run mypy src tests]
[test command, e.g. uv run pytest -q]
[drift-check command, e.g. python scripts/check_drift.py]
```

Size budget: prune completed migration notes and stale workarounds quarterly
so this file stays short enough to read in full on every task.
````

---

## B.2 Lightweight ADR Template

Write one Architectural Decision Record whenever a choice is expensive to reverse: storage engines, authentication boundaries, dependency policies, retry semantics, or security defaults. Keep each file under one page. Never rewrite an accepted ADR's decision after the fact; record a replacement ADR and update the `Status` and `Superseded by` fields on the original.

```markdown
# ADR NNNN — [Short Imperative or Noun-Phrase Title]

- **Status:** Proposed | Accepted | Deprecated | Superseded
- **Date:** YYYY-MM-DD
- **Supersedes:** None | ADR-XXXX
- **Superseded by:** None | ADR-YYYY

## Context

[Two to four concise sentences describing the problem, constraints, and forces
driving this decision. Name the concrete operational, security, or team risks
that make doing nothing unacceptable. Link relevant specs or incidents.]

1. **[Risk or constraint 1]:** [specific failure mode, e.g. SSRF to metadata IP].
2. **[Risk or constraint 2]:** [e.g. cold-start budget, compliance rule].

## Decision

[State the chosen option in plain, direct language. Number each binding rule so
reviewers and agents can trace it directly to code and tests.]

1. [Implement X behind port Y in `src/path/to/module`.]
2. [Enforce security/performance rule Z with explicit safe default.]
3. [Avoid dependency or shortcut W because of reason.]

## Consequences

- **Positive:** [what becomes simpler, safer, or easier to test.]
- **Positive:** [which existing seams stay untouched.]
- **Trade-off:** [what you intentionally gave up — latency, flexibility, etc.]

## Residual Risks

- **[Risk]:** [what this decision mitigates only partially, e.g. DNS rebinding
  between validation and connect]. **Follow-up trigger:** [the threshold or
  milestone that justifies investing in a stronger control, such as pinning
  resolved IPs, adding an egress proxy, or introducing a durable outbox].
```

---

## B.3 Mermaid Diagram Starter Templates

Store canonical `.mmd` sources in `docs/diagrams/` (and mirror them identically if your documentation build lives in a separate folder). Keep these three diagrams short enough to inspect inside a pull request diff. They are shown inside plain `text` fences so you can copy them directly into `.mmd` files without triggering nested Markdown rendering.

### System Context Flowchart (`docs/diagrams/context.mmd`)

```text
flowchart LR
    primary["Primary Actor<br/>(Person)"]
    admin["Admin / Operator<br/>(Person)"]

    system["Service Name<br/>(Runtime / Framework)"]

    db[("Primary Datastore<br/>(Local / Production)")]
    ext["External Provider<br/>(Email / Webhook / API)"]

    primary -->|"Core actions<br/>(Auth / Idempotency header)"| system
    admin -->|"Admin actions<br/>(Scoped role / API key)"| system
    system -->|"Reads and writes domain state"| db
    system -->|"Signed outbound events"| ext
```

### State Machine (`docs/diagrams/lifecycle-state.mmd`)

```text
stateDiagram-v2
    state "Entity Lifecycle" as EntityLifecycle {
        [*] --> DRAFT
        DRAFT --> OPEN: open_entity()
        DRAFT --> CANCELLED: cancel_entity()
        OPEN --> FULL: final_slot_taken
        FULL --> OPEN: slot_released (queue empty)
        OPEN --> CANCELLED: cancel_entity()
        FULL --> CANCELLED: cancel_entity()
        CANCELLED --> [*]
    }

    state "Work Item Lifecycle" as ItemLifecycle {
        [*] --> CONFIRMED: capacity available
        [*] --> WAITLISTED: entity FULL
        WAITLISTED --> PROMOTED: promote_next()
        CONFIRMED --> CANCELLED: cancel_item()
        WAITLISTED --> CANCELLED: cancel_item()
        PROMOTED --> CANCELLED: cancel_item()
        CANCELLED --> [*]
    }
```

### Sequence Diagram (`docs/diagrams/core-sequence.mmd`)

```text
sequenceDiagram
    actor C as Client / Actor
    participant API as HTTP Route
    participant SVC as Application Service
    participant REPO as Repository Port
    participant EXT as Outbound Adapter

    C->>API: POST /resources (Idempotency-Key: k1)
    API->>SVC: create_resource(payload, idempotency_key=k1)
    SVC->>REPO: get_by_idempotency_key(k1)
    REPO-->>SVC: None
    SVC->>REPO: save_resource(CONFIRMED)
    SVC->>EXT: send_event(RESOURCE_CREATED)
    EXT-->>SVC: ok (or fail-open warning logged)
    API-->>C: 201 Created (CONFIRMED)
```

> **Naming-Alignment Tip for AST Drift Checks:** Automated drift scripts (like `scripts/check_drift.py`) match diagram tokens directly against your code's abstract syntax tree. Keep state labels **character-for-character identical** to your Python `Enum` member names (`DRAFT`, `OPEN`, `FULL`, `CANCELLED`), keep participant operation names identical to your `Protocol` method names (`get_by_idempotency_key()`, `select_next()`), and avoid synonym labels such as "Canceled" or "Awaiting". Consistent spelling lets a 100-line script catch stale diagrams in CI before an agent reads the wrong contract.

---

## B.4 Use-Case + NFR Specification Template

This template is adapted from *open-swe-book* section 5.3.1 (Thomas Hastings and contributors, commit `a16935d`, CC BY-SA 4.0) and extended with the NFR table and traceability matrix used in Chapters 3 and 9. Pay closest attention to **Postconditions (on failure)**: that section captures the invariant your error handling and tests must prove when a dependency drops mid-flight.

```markdown
# Specification: [Feature or Service Name]

- **Status:** Draft | Ready | Implemented
- **Milestone / Tag:** [e.g. v1.0 / ch09]
- **Related ADRs:** [ADR-0001, ADR-0002]

## Use Case: UC-XX — [Short Verb-Noun Goal]

- **Primary actor:** [Who initiates the goal]
- **Supporting actors:** [External systems, background workers, or approvers]
- **Goal:** [Single observable outcome the primary actor wants to achieve]
- **Scope:** [System boundary under design — e.g. API service and DB adapter]
- **Level:** Summary | User goal | Subfunction
- **Brief:** [Two sentences summarising the interaction and outcome.]

### Stakeholders and Interests
- **[Stakeholder 1]:** [What they require and what harm they want prevented.]
- **[Stakeholder 2]:** [Compliance, audit, latency, or integrity interest.]

### Preconditions
- [Truth that must hold before the use case starts, e.g. caller authenticated.]
- [Required domain state, e.g. parent record exists in `OPEN` status.]

### Trigger
- [The event that initiates the flow, e.g. `POST /resources` arrives.]

### Main Flow (Success Scenario)
1. [Actor submits validated input and optional `Idempotency-Key`.]
2. [System checks idempotency store; on hit, returns saved result verbatim.]
3. [System verifies domain invariants and authorisation scope.]
4. [System persists the state transition via the repository port.]
5. [System emits a structured notification or audit event.]
6. [System returns the response contract with the new status.]

### Alternative and Extension Flows
- **A1. [Duplicate idempotency key]** *(step 2)* — return original result;
  do not consume capacity or re-emit notifications.
- **A2. [Validation or invariant conflict]** *(step 3)* — reject with `422`
  or `409`; leave stored state unchanged.
- **B1. [Downstream notification failure or timeout]** *(step 5)* — log a
  sanitised warning without raising; do not roll back the committed record.

### Postconditions (on success)
- [Exact state recorded once and verifiable via repository or API.]
- [Audit/notification event emitted with IDs, event type, and UTC timestamp.]

### Postconditions (on failure)
- [What must remain true if any step aborts — e.g. no partial write, no
  duplicate charge/seat, no secret leaked in logs or error bodies.]

## Non-Functional Requirements (NFRs)

| ID | Category | Measurable Requirement | Verification Method |
|---|---|---|---|
| **NFR-1** | Latency | p95 < [X] ms under warm execution (excluding cold start and async webhooks). | Benchmark or load probe |
| **NFR-2** | Idempotency | Replaying the same `Idempotency-Key` returns the original result with zero duplicate side effects. | Unit, contract, and API tests |
| **NFR-3** | Auditability | Every state transition emits a structured event with entity ID, actor/role, event type, and UTC timestamp. | Observer spy test |
| **NFR-4** | Authorisation / SSRF | Require scoped credentials verified via constant-time comparison; reject wrong roles (`403`) and invalid keys (`401`). For outbound URLs, enforce HTTPS, block private/loopback/link-local/metadata IPs before connect, and disable automatic HTTP redirects. | API AppSec + redirect handler tests |

## Traceability Matrix

| Requirement | Use Case | Target Module / Port | Verification Test Suite |
|---|---|---|---|
| NFR-1 | UC-XX | `src/[pkg]/api/` | `tests/test_perf.py` |
| NFR-2 | UC-XX | `src/[pkg]/ports/repositories.py` | `tests/test_repository_contract.py` |
| NFR-3 | UC-XX | `src/[pkg]/ports/notifications.py` | `tests/test_service.py` |
| NFR-4 | UC-XX | `src/[pkg]/api/`, `adapters/webhook.py` | `tests/test_api.py`, `tests/test_security.py` |
```

---

## B.5 Human PR & AI-Assisted PR Review Checklist

Paste this into `.github/pull_request_template.md`. The first block applies to every pull request, regardless of who typed the code. The second block targets the specific failure modes that slip past green unit tests when a coding agent generates the diff quickly.

```markdown
## Summary
- **What changed:** [one to two sentences]
- **Linked spec / ADR:** [e.g. `docs/specs/<feature>.md`, `ADR-0003`]
- **Agent-assisted?** Yes / No (if Yes, complete **both** checklist sections)

## Standard Baseline Checks (All PRs)
- [ ] Diff stays focused on the task; unrelated formatting and refactors removed.
- [ ] Public API contracts, error codes, and database schemas stay compatible
      (or have an explicit migration and ADR).
- [ ] Domain boundaries hold: no direct DB drivers or HTTP clients in routes
      or domain services.
- [ ] Matching diagrams in `docs/diagrams/*.mmd` and `AGENTS.md` updated in
      the same PR when enums, ports, or containers changed.
- [ ] Edge cases covered by deterministic tests (empty input, boundary values,
      duplicate replay, unauthorised caller, downstream timeout).
- [ ] Lint, type-check, tests, and drift checks pass on the current commit.

## AI-Specific Failure-Mode Checks (Agent-Assisted PRs)
- [ ] **HTTP client defaults audited:** inspected real outbound client code
      (not just offline fake-transport tests) to confirm automatic 3xx
      redirects are disabled or re-validated against SSRF, and timeouts are
      bounded explicitly.
- [ ] **Claims re-verified from tool output:** test counts, coverage figures,
      and "all checks passed" notes were confirmed directly from real command
      output rather than copied from an agent summary.
- [ ] **Guarded tests untouched:** `tests/test_characterisation.py` (or
      equivalent contract tests) were not weakened, skipped, mocked around,
      or rewritten to force green builds.
- [ ] **No clone sprawl:** checked for copy-pasted helpers, redundant wrapper
      classes, or parallel implementations that duplicate an existing utility.
- [ ] **No secret leakage:** verified keys, tokens, and credentials never
      appear in diffs, fixtures, exception strings, or captured log output.
- [ ] **No unapproved runtime dependencies:** reviewed `pyproject.toml`,
      `package.json`, and lockfiles; no unapproved packages or version jumps
      were slipped in to solve a small helper task.
```
