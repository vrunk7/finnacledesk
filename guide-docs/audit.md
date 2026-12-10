# Audit Trail: Module 3a

## Start, 2026-12-10T11:06:31Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide-history modules 1 and 2 context, existing files (`server.py`, `mcp_runtime.py`, test file, data files), and pyproject.toml.
**Decision:** Starting Module 3a. Next stage is Requirements.

## Requirements, 2026-12-10T11:20:59Z
**Student said:** "Proceed"
**Done:** Student approved proceeding with recommended answers for all five verification questions.
**Decision:** Moving to write requirements.md with these choices: empty list for no claims, specific error messages, pass-through date formatting, log asker_id only, unspecified order for same-date submissions.

## Requirements correction, 2026-12-10T11:24:58Z
**Student said:** "I want the claims to be sorted based on descending order of expense date and not submitted on"
**Done:** Correcting FR5 to sort by expense_date descending instead of submitted_on.
**Decision:** Sort order changed to expense_date (most recent expense first), which is more useful for employees reviewing their spending.

## Execution Plan, 2026-12-10T11:30:03Z
**Student said:** "Proceed"
**Done:** Requirements approved.
**Decision:** Moving to write execution plan.

## Code Generation Plan, 2026-12-10T11:32:18Z
**Student said:** "Proceed"
**Done:** Execution plan approved.
**Decision:** Moving to write code generation plan.

## Code and Test Run, 2026-12-10T11:36:53Z
**Student said:** "Proceed"
**Done:** Code generation plan approved.
**Decision:** Starting code implementation.

## Finish, 2026-12-10T11:42:22Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 3a: the claims tool\"."
**Done:** Code implementation complete. All tests pass. Module 3a is ready.
**Decision:** Preparing Finish entry and commit.

---

## Module 3a: Finish

**Delivered:**
- Added `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`
- Tool reads asker from system metadata (never from AI model's arguments)
- Empty Pydantic input model ensures zero parameters
- Returns employee's own claims only, sorted by expense_date descending
- All 7 tests pass, tools_check verifies correct filtering, check.py reports 8/8 PASS

**Security guardrails enforced:**
- G1 (No cross-employee access): Tool has no inputs; asker_id comes from system metadata only
- G2 (Fail without asker): ValueError raised if asker_id missing from metadata
- G3 (No stdout pollution): All logging goes to stderr via logger.info()

**What was tested:**
1. `uv run pytest tests/test_module3a.py`: "7 passed in 8.83s"
2. `uv run tools_check.py --as E017`: Returns 1 claim (EXP-0033 for E017 only)
3. `uv run tools_check.py --as E012`: Returns 2 claims (EXP-0031, EXP-0027, both E012, expense_date descending)
4. `uv run check.py`: "Results: 8/8 checks passed"

**How the tool enforces privacy:**
The AI model writes a tool's arguments, so giving it a parameter to name an employee would let it access anyone's claims. This tool accepts zero parameters (enforced by `GetMyExpenseClaimsInput(BaseModel)` with no fields). The employee ID comes from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets from the authenticated session before calling the MCP server. The model never sees or controls this value.

**Files changed:**
- `finnacle_mcp_server/server.py`: Added csv import, GetMyExpenseClaimsInput model, and get_my_expense_claims tool function

**Module scope met:** One tool for private data, following the existing MCP pattern. Ready for module 3b (the agent that decides when to call this tool).
