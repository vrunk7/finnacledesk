# Module 4: Requirements for decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed expense claim is approved, refused, or needs manager review, using three rules in plain Python. The function must be pure (no AI calls, no files, no database, no system clock) so it's easy to test and impossible to fool.

## Functional requirements

### FR-1: Apply the meal limit rule (FIN-001)
The function checks the claim amount against the meal limit for the employee's grade from the rules dictionary. A claim at or under the limit passes this check. If the grade has no limit in the rules, or the grade is empty, the check fails.

**How tested:** Test a claim at the limit (passes), one rupee over (fails), different grades with different limits, and an unknown grade (fails).

### FR-2: Apply the deadline rule (FIN-003)
The function checks that the expense date is at most `max_age_days` old, counting from `today`. An expense exactly 30 days old passes; 31 days old fails. Dates are compared as `datetime.date` objects, never as text.

**How tested:** Test an expense exactly 30 days old (passes) and 31 days old (fails).

### FR-3: Apply the duplicate rule (FIN-008)
The function checks that no earlier claim from the same employee has the same vendor and expense date. Vendor names are normalized: leading and trailing spaces stripped, internal spaces collapsed to one, and converted to uppercase. The check uses a set of (normalized_vendor, date) pairs built once from `earlier_claims`, so each lookup is O(1) regardless of claim history size.

**How tested:** Test a duplicate (same vendor and date, with different capitalization and spacing), the same vendor on a different date (not a duplicate), and that a duplicate takes priority over a deadline failure.

### FR-4: Return the decision and checks
The function returns a dict with:
- `decision`: "approved" if all three rules pass, "refused" if FIN-008 or FIN-003 fails, "manager_review" if FIN-001 fails or anything is unclear.
- `decided_by`: "AUTO-001" if approved, "FIN-008" if refused for duplicate, "FIN-003" if refused for deadline, "" (empty) if manager_review.
- `checks`: a list of three dicts, one per rule in order (FIN-001, FIN-003, FIN-008), each with `rule_id`, `name`, `checked` (a string saying what was compared), and `passed` (boolean).

**How tested:** Test that all three checks always run and appear in the result, and that the `checked` field shows real values.

## Guardrails

### GR-1: Pure function, no side effects
The function does not call an AI, read files, query a database, or check the system clock. Everything it needs arrives as arguments. This makes the decision testable, auditable, and impossible to manipulate through prompt injection or external data changes.

**Enforced by:** The function signature accepts all inputs as parameters. The tests run without any keys, files, or database setup.

### GR-2: Fail safe, never approve unclear claims
Anything not clearly fine goes to "manager_review", never to "approved". This includes: amount over the meal limit, a grade with no meal limit on the rule card, an empty grade, missing or invalid data (empty vendor, unparseable date, None amount).

**Enforced by:** The code checks for the grade in the meal_limit dict and defaults to manager_review if not found. The final decision is "approved" only when all three rule checks pass.

### GR-3: Refusals stand firm
If a claim is refused (duplicate or too old), that decision stands. A refused claim never becomes manager_review just because another check also failed.

**Enforced by:** The decision logic checks FIN-008 first (duplicate), then FIN-003 (deadline), and only considers FIN-001 (meal limit) for the approve/review choice. Tests confirm a duplicate wins over a deadline failure.

## Summary (90 words)
`decide_claim()` applies three rules to a confirmed claim: FIN-001 checks the meal limit for the employee's grade, FIN-003 checks the 30-day deadline, and FIN-008 checks for duplicates using normalized vendor names and dates. All three checks run every time and return in the result. A claim passing all three is approved; a duplicate or late claim is refused; anything else (over limit, unknown grade, bad data) goes to manager review. The function is pure Python with no external calls, so its decision can't be manipulated.
