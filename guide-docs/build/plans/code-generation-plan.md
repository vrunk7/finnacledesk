# Code Generation Plan: Module 3a

## Steps

- [x] **Step 1:** Create the empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields, placed before the tool function.

- [x] **Step 2:** Write the tool function signature: `def get_my_expense_claims(ctx: Context) -> str:` with the `@mcp.tool()` decorator. No input parameters beyond `ctx`.

- [x] **Step 3:** Write the docstring describing what the tool returns, the 8 fields (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on), date format (YYYY-MM-DD), amount units (rupees), and that it takes no input.

- [x] **Step 4:** Read the asker_id from context: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`. If `None`, raise `ValueError("Missing asker_id in request metadata")`.

- [x] **Step 5:** Add logging to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`.

- [x] **Step 6:** Read and parse the CSV file `data/expense_claims.csv` using Python's `csv.DictReader`. Open with encoding="utf-8".

- [x] **Step 7:** Filter the claims list to keep only rows where `row["employee_id"] == asker_id`.

- [x] **Step 8:** Sort the filtered claims by `expense_date` in descending order (newest first). Use `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`.

- [x] **Step 9:** Return the sorted list as JSON using `json.dumps(claims, ensure_ascii=False)`.

- [x] **Step 10:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass.

- [x] **Step 11:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033.

- [x] **Step 12:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 then EXP-0027.

- [x] **Step 13:** Run `uv run check.py` and verify all checks pass.

## Implementation Notes

- Import `csv` at the top of the file (it's part of the standard library).
- The `json` module is already imported.
- The `Context` type is already imported from `mcp.server.fastmcp`.
- The `logger` is already configured at the top of the file.
- Follow the existing code style: 4-space indentation, type hints on function signatures.
- Place the new tool after the `search_handbook` tool, following the comment "# Module 3a: add the get_my_expense_claims tool below this line."
