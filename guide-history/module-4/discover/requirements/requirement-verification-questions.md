# Module 4: Requirement verification questions

## Question 1: Duplicate detection scope
When checking for duplicates (FIN-008), should the comparison look at:
- **A. Only claims from the same employee** (recommended)
- B. All claims across all employees
- C. Only approved claims from the same employee
- D. Other (please describe)

**Why this matters:** The function receives `earlier_claims` as a parameter, which the caller (`claim_decision.py`) loads for one employee. This suggests we check duplicates within one employee's history only, but I want to confirm that's your intent.

[Answer]: A

---

## Question 2: Vendor normalization details
When normalizing vendor names for duplicate detection, should we:
- **A. Strip leading/trailing spaces, collapse internal spaces to one, and convert to uppercase** (recommended)
- B. Only strip leading/trailing spaces and convert to uppercase
- C. Remove all spaces entirely and convert to uppercase
- D. Other (please describe)

**Why this matters:** The test shows "CAFE AROMA" matching "Cafe  Aroma " (extra internal and trailing space). Option A handles this case cleanly while keeping vendor names readable in the check output.

[Answer]: A

---

## Question 3: Date comparison for the deadline
When checking if an expense is within 30 days (FIN-003), should we:
- **A. Compare (today - expense_date).days <= 30** (recommended)
- B. Count days inclusive of both dates
- C. Use a different calculation
- D. Other (please describe)

**Why this matters:** The test shows expense_date "2026-11-09" passes when today is "2026-12-09" (exactly 30 days), and "2026-11-08" fails (31 days). Option A matches this behavior: 30 days or less passes, 31 or more fails.

[Answer]: A

---

## Question 4: Check order and early exit
When a claim fails multiple rules, should the function:
- **A. Run all three checks every time, then decide the final result based on priorities** (recommended)
- B. Stop checking as soon as one rule fails
- C. Other (please describe)

**Why this matters:** The return value includes a "checks" list showing all three rules. Option A means every check always runs, which gives complete visibility into the claim's status. The test "a_duplicate_wins_over_the_deadline" confirms that when both fail, FIN-008 (duplicate) takes priority in the final decision.

[Answer]: A

---

## Question 5: Missing or malformed data
If the claim has a missing or invalid field (empty vendor, invalid date format, None for amount), should the function:
- **A. Send to manager_review with decided_by ""** (recommended)
- B. Raise an exception
- C. Try to proceed with what's available
- D. Other (please describe)

**Why this matters:** Real data can be incomplete. Option A is safest: anything unclear goes to a person, never to automatic approval or refusal.

[Answer]: A

---

## Question 6: Expense date parsing
The claim's expense_date arrives as a string "YYYY-MM-DD". Should the function:
- **A. Parse it to datetime.date using date.fromisoformat()** (recommended)
- B. Assume it's already a date object
- C. Parse it with a different method
- D. Other (please describe)

**Why this matters:** The docstring says the claim has "expense_date (YYYY-MM-DD)", and the test file passes strings. Option A handles the string-to-date conversion safely.

[Answer]: A

---

## Assumptions

Based on the given files and tests, I'm assuming:

1. **The three rules run in order** (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate), but all three checks always run to populate the "checks" list.

2. **The final decision follows this priority:** If FIN-008 fails (duplicate), the decision is "refused" with decided_by "FIN-008", regardless of other rules. If FIN-003 fails (too old) but no duplicate, the decision is "refused" with decided_by "FIN-003". If FIN-001 fails (over limit) or the grade has no limit, the decision is "manager_review" with decided_by "". Only when all three pass does the decision become "approved" with decided_by "AUTO-001".

3. **The "checks" list always contains exactly three items** in the order FIN-001, FIN-003, FIN-008, each showing what was compared and whether it passed.

4. **Earlier claims arrive as a list of dicts,** each containing at least "vendor" and "expense_date" keys, as shown in `claim_decision.py`'s call to `claims_store.get_claims_for()`.

5. **Empty grade or missing meal limit for a grade** means the claim should go to manager_review, not approval, as shown in test_no_known_limit_for_the_grade.

Please answer each question and confirm or correct these assumptions.
