# Execution Plan: Module 3a

## Files to Change

**1. `finnacle_mcp_server/server.py`**  
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only application file that changes.

## Work Units

**Unit 1: Add the tool**
- Create an empty Pydantic input model (no fields) to enforce zero inputs
- Declare the tool function with `@mcp.tool()` decorator
- Read `asker_id` from context metadata with `getattr()`
- Raise ValueError if no asker_id
- Read and parse `data/expense_claims.csv`
- Filter to claims where `employee_id` matches the asker
- Sort by `expense_date` descending
- Return as JSON
- Add logging to stderr

**Unit 2: Verify**
- Run `uv run pytest tests/test_module3a.py` (all 7 tests must pass)
- Run `uv run tools_check.py --as E017` (expect 1 claim: EXP-0033)
- Run `uv run tools_check.py --as E012` (expect 2 claims in correct order)
- Run `uv run check.py` (all checks must pass)

## Tests to Write

None. The test file `tests/test_module3a.py` is locked and already complete.

## What Will Not Be Done

- No changes to `mcp_runtime.py`, `handler.py`, or any other existing files
- No pagination or filtering beyond employee_id
- No validation of CSV data format or date parsing
- No integration with the chat page (that's module 3b)
- No additional test files (the locked tests are sufficient)
