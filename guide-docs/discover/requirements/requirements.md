# Requirements: Module 3a - Employee Expense Claims Tool

## Goal

Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims from the CSV data. The tool enforces data privacy: an employee can only see their own claims, and the system determines who is asking—never the AI model.

## Functional Requirements

**FR1: Tool declaration**  
The tool is declared in `finnacle_mcp_server/server.py` using FastMCP's `@mcp.tool()` decorator, following the pattern of the existing `search_handbook` tool.

**FR2: Zero inputs**  
The tool accepts no input parameters. Its Pydantic input model is an empty BaseModel with no fields, so the AI model has no way to specify an employee ID or filter.

**FR3: Read asker from metadata**  
The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is missing, the tool raises a ValueError with the message "Missing asker_id in request metadata".

**FR4: Load and filter claims**  
The tool reads `data/expense_claims.csv`, filters to rows where `employee_id` matches the asker, and returns them as a list of dictionaries. Each dictionary has these fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`.

**FR5: Newest first**  
Claims are sorted by `expense_date` in descending order (most recent expense first). Within the same expense date, order is unspecified.

**FR6: JSON output**  
The tool returns JSON text. For an employee with no claims, it returns `[]`.

**FR7: Clear description**  
The tool's docstring describes what it returns, states that dates are in YYYY-MM-DD format, amounts are in rupees, and explicitly says it takes no input.

**FR8: Logging**  
The tool logs to standard error (not stdout) using Python's logging module, recording which employee called it: `"get_my_expense_claims called by E017"`.

## Guardrails

**G1: No cross-employee access**  
The tool filters by the asker_id from the system metadata. The AI model writes the tool's arguments, so the tool must give it no parameter that could name a different employee. This is enforced by FR2 (zero inputs) and tested by test_an_employee_sees_only_their_own_claims and test_the_tool_takes_no_inputs.

**G2: Fail without asker**  
If `asker_id` is missing from the request metadata, the tool raises an error immediately rather than returning all claims or guessing. This is tested by test_a_call_with_no_asker_is_refused.

**G3: No stdout pollution**  
The MCP protocol uses stdout for communication. Any print() or logging to stdout breaks the connection. All logging must go to stderr. This is verified by running tools_check.py, which would fail if stdout were broken.

## How Each Requirement Will Be Tested

- **FR1, FR2:** `test_the_tool_exists()` checks the tool is listed by the MCP server. `test_the_tool_takes_no_inputs()` checks the input schema has no properties.
- **FR3, G2:** `test_a_call_with_no_asker_is_refused()` calls the tool without metadata and expects an error mentioning "asker".
- **FR4, G1:** `test_an_employee_sees_only_their_own_claims()` calls as E017 and expects only EXP-0033. `test_an_unknown_employee_gets_no_claims()` calls as E999 and expects `[]`.
- **FR5:** `test_claims_come_newest_first()` calls as E012 (who has 2 claims) and checks they're in order EXP-0031 then EXP-0027 by expense date (2026-12-02 before 2026-11-20).
- **FR6, FR7:** `test_each_claim_has_the_described_fields()` checks all 8 fields are present and `expense_date` is formatted as YYYY-MM-DD.
- **FR8, G3:** `uv run tools_check.py --as E017` and `--as E012` will print the returned claims. If logging goes to stdout, these commands fail.
- **All:** `uv run check.py` runs linters and type checks to ensure code quality.

## Out of Scope

Pagination, filtering by status or date range, and validating CSV data format are not part of this module. The tool returns all claims for the asker as-is from the CSV.
