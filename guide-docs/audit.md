# Module 4 audit trail

## Start, 2026-12-10T16:27:34Z
**Student said:**
```
FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.
```

**Done:** Read the given files (`claim_rules.py`, `claim_decision.py`, `receipt_reader.py`, the tests, and the rule card), created the guide-docs folder, and prepared for the requirements stage.

**Decision:** Moving to Requirements stage to write verification questions.

## Requirements, 2026-12-10T16:36:50Z
**Student said:** "Proceed"
**Done:** Student approved proceeding with recommended options (all A's) and the stated assumptions. Wrote requirements.md.
**Decision:** Requirements approved, moving to Execution plan.

## Execution plan, 2026-12-10T16:47:01Z
**Student said:** "proceed ahead"
**Done:** Wrote execution-plan.md identifying claim_rules.py as the one file to change, the tests to run, and the implementation approach.
**Decision:** Execution plan approved, moving to Code generation plan.

## Code generation plan, 2026-12-10T16:49:16Z
**Student said:** "Proceed"
**Done:** Wrote code-generation-plan.md with 8 steps: normalize vendors, build duplicate set, parse dates, check the three rules, determine decision, return result.
**Decision:** Code generation plan approved, now implementing the code.

## Code and test run, 2026-12-10T17:39:24Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 4: deciding a claim in code\"."
**Done:** Implemented decide_claim() with helper function _normalize_vendor(), set-based duplicate detection, date parsing, the three rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate), and decision logic. All tests pass: 11/11 module 4 tests, 43/43 total tests, RC-14 approved (AUTO-001), 8/8 check.py checks.
**Decision:** Code complete and tested, now updating documents and preparing for commit.

## Finish, 2026-12-10T17:39:35Z
**Module 4 complete:** Implemented `decide_claim()` in `claim_rules.py` with three rules in pure Python:
- FIN-001 checks meal limit by grade (at or under passes, over or unknown goes to manager review)
- FIN-003 checks 30-day deadline using date arithmetic (30 days passes, 31 fails)
- FIN-008 checks duplicates using a set of normalized (vendor, date) pairs for O(1) lookup

All rules run every time. Duplicates are refused (FIN-008), late claims are refused (FIN-003), claims passing all three are approved (AUTO-001), anything unclear goes to manager review. Vendor normalization strips spaces, collapses internal spaces, converts to uppercase. The function is pure: no AI, no files, no database, no clock.

**Tests:** 11/11 module 4 tests pass, 43/43 total tests pass, RC-14 approved automatically (AUTO-001), 8/8 check.py pass.

**Files changed:** claim_rules.py (added _normalize_vendor() and filled in decide_claim())

**Suggestion for future work:** Add a rule to check if the receipt category matches the expense type being claimed (e.g., a "taxi" receipt shouldn't be filed as a meal).
