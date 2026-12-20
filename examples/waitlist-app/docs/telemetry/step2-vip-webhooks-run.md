# Telemetry Log — Step 2 Agentic Feature Build (`feat/vip-priority-webhooks`)

**Base commit:** `f7c9ff1` (`main` after adding `AGENTS.md`, spec, ADR-0003, and `scripts/check_drift.py`)
**Feature branch:** `feat/vip-priority-webhooks`
**Target milestone:** `ch09`

## 1. Inputs Given to the Coding Agent

The isolated `Waitlist Feature Agent` subagent was instructed to work strictly from repository artifacts:
- `examples/waitlist-app/AGENTS.md`
- `examples/waitlist-app/docs/specs/vip-priority-and-webhooks.md`
- `examples/waitlist-app/docs/adr/0003-webhook-delivery-and-ssrf-boundaries.md`
- `examples/waitlist-app/docs/diagrams/*.mmd` (`domain-class.mmd` and `c4-containers.mmd`)

No implementation code was provided in the prompt.

## 2. Timing

- **Agent launch:** `2026-12-20T10:22:56+08:00`
- **Agent completion:** `2026-12-20T10:26:17+08:00`
- **Agent elapsed wall time:** **3 min 21 s**

*(Note: token counts are not exposed by the subagent runtime, so this log records wall-clock time, diff size, test counts, and exact check outcomes without fabricating token figures.)*

## 3. Diff Summary (vs. `main` at `f7c9ff1`)

**Modified tracked files (6 files, +131 / -11 lines):**
- `examples/waitlist-app/src/waitlist_app/domain/strategies.py` (`+20 / -1`) — added `VipPriorityPromotionStrategy`
- `examples/waitlist-app/src/waitlist_app/factory.py` (`+45 / -2`) — added `create_promotion_strategy()` and `create_observers()`
- `diagrams/domain-class.mmd` & `examples/waitlist-app/docs/diagrams/domain-class.mmd` (`+31` each)
- `diagrams/c4-containers.mmd` & `examples/waitlist-app/docs/diagrams/c4-containers.mmd` (`+3 / -3` each)

**New files (2 files, 836 lines before this log):**
- `examples/waitlist-app/src/waitlist_app/adapters/webhook.py` — **217 lines** (199 lines from agent + 18 lines from human review redirect fix)
- `examples/waitlist-app/tests/test_vip_and_webhooks.py` — **619 lines** (604 lines from agent + 15 lines from redirect test)

**Guarded files verified completely untouched (`git diff` empty):**
- `examples/waitlist-app/src/waitlist_app/services/waitlist_service.py`
- `examples/waitlist-app/tests/test_characterisation.py`
- `examples/waitlist-app/pyproject.toml` (zero new runtime dependencies)

## 4. What Passed on First Try vs. What Got Caught

### Automated checks during agent run
- `pytest` — **89 passed** on first run (baseline: **43 passed**, delta: **+46 tests**).
- `ruff check .` — **6 issues on pass 1** (`SIM102` nested `if` in `_is_disallowed_ip`, four `E501` line-length violations, one `I001` import order issue); fixed on pass 2 (`All checks passed!`).
- `mypy src tests` — **1 error on pass 1** (unused `# type: ignore[attr-defined]`); fixed on pass 2 (`Success: no issues found in 25 source files`).
- `python scripts/check_drift.py` — **passed** (8 state enum members, 9 protocol methods, 10 `AGENTS.md` doc refs, 5 diagram mirrors).

### Human code review catches (post-agent)
1. **Redirect-based SSRF bypass (NFR-5, security catch):** `_default_transport` used `urllib.request.urlopen()`, which follows HTTP `301`/`302`/`303`/`307`/`308` redirects automatically. A public HTTPS webhook returning `302 -> http://169.254.169.254/latest/meta-data/` would bypass `validate_webhook_url()`. **Fix:** added `_NoRedirectHandler(urllib.request.HTTPRedirectHandler)` with `urllib.request.build_opener(...)` and `test_no_redirect_handler_blocks_ssrf_redirects()` (+1 test → **90 passed**). During the fix, `mypy` also caught an unnecessary `# type: ignore[override]` and `func-returns-value` on returning bare `None` instead of `urllib.request.Request | None`; fixed cleanly.
2. **Self-reported arithmetic discrepancy:** the agent's prose summary claimed "52 new test cases", whereas `pytest` collected **89** tests vs. the **43** baseline (**+46**, not +52). Always verify counts from tool output rather than agent summaries.

## 5. Final Verified Check Outputs

- `uv run --directory examples/waitlist-app ruff check .` → `All checks passed!`
- `uv run --directory examples/waitlist-app mypy src tests` → `Success: no issues found in 25 source files`
- `uv run --directory examples/waitlist-app pytest -v` → `90 passed, 1 warning in 2.28s`
- `python scripts/check_drift.py` → `Checked 8 state enum member(s), 9 protocol method(s), 10 AGENTS.md doc ref(s), 5 diagram mirror(s). Drift check passed.`
