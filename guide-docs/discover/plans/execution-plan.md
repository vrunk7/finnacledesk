# Module 4: Execution plan

## Files to change
1. `claim_rules.py` - Fill in the `decide_claim()` function with the three rules

## Files to add
None. All supporting code is already in place.

## Tests to write
None. The tests are locked in `tests/test_module4.py` and must not be changed.

## Tests to run
1. `uv run pytest tests/test_module4.py` - The module 4 tests
2. `uv run pytest` - All tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - End-to-end test through the chat page route
4. `uv run check.py` - Code quality checks

## What we will NOT do
- Change any given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`)
- Modify the locked test file `tests/test_module4.py`
- Add AI calls, file I/O, database queries, or system clock calls inside `decide_claim()`
- Add extra features beyond the three rules

## Implementation approach
The work is one unit: implement `decide_claim()` with the three rules in order. The function will:

1. Build a set of normalized (vendor, date) pairs from `earlier_claims` for O(1) duplicate lookup
2. Parse the claim's expense_date string to a `datetime.date` object
3. Check FIN-001: Look up the meal limit for the employee's grade and compare with the claim amount
4. Check FIN-003: Calculate days between expense_date and today, compare against max_age_days
5. Check FIN-008: Normalize the claim's vendor and check if (normalized_vendor, expense_date) is in the set
6. Build the checks list with all three results
7. Decide the final decision and decided_by based on which rules passed/failed
8. Return the result dict

Each check will record what was compared in a human-readable string so the desk can show it in the UI.
