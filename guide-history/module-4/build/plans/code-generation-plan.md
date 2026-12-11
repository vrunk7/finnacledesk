# Module 4: Code generation plan

## Steps to implement decide_claim()

### Step 1: Helper function for vendor normalization
- [x] Write a helper function `_normalize_vendor(vendor: str) -> str` that strips leading/trailing spaces, collapses internal spaces to one, and converts to uppercase
- [x] This keeps the normalization logic in one place and makes the duplicate check readable

### Step 2: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set
- [x] Loop through `earlier_claims` and add `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` to the set
- [x] This gives O(1) lookup for each duplicate check

### Step 3: Parse the expense date
- [x] Convert `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`
- [x] Handle any parsing errors by treating them as "unclear data" that goes to manager_review

### Step 4: Check FIN-001 (meal limit)
- [x] Get the employee's grade from `claim["grade"]`
- [x] Look up the meal limit in `rules["meal_limit"]` for that grade
- [x] Compare `claim["amount"]` against the limit
- [x] Build the check dict with rule_id "FIN-001", name "Meal limit for grade", checked showing the amount vs limit, and passed True/False
- [x] If the grade is not in the meal_limit dict or is empty, the check fails

### Step 5: Check FIN-003 (deadline)
- [x] Calculate `(today - expense_date).days`
- [x] Compare against `rules["max_age_days"]` (30)
- [x] Build the check dict with rule_id "FIN-003", name "Within deadline", checked showing days old vs max_age_days, and passed True/False
- [x] 30 days or less passes, 31 or more fails

### Step 6: Check FIN-008 (duplicate)
- [x] Normalize `claim["vendor"]` using the helper function
- [x] Check if `(normalized_vendor, expense_date)` is in the set built in step 2
- [x] Build the check dict with rule_id "FIN-008", name "Not a duplicate", checked showing vendor and date, and passed True/False
- [x] If the tuple is in the set, the check fails (it's a duplicate)

### Step 7: Determine the decision and decided_by
- [x] If FIN-008 failed (duplicate), return decision "refused" with decided_by "FIN-008"
- [x] Else if FIN-003 failed (too old), return decision "refused" with decided_by "FIN-003"
- [x] Else if all three checks passed, return decision "approved" with decided_by "AUTO-001"
- [x] Else (FIN-001 failed or unclear data), return decision "manager_review" with decided_by ""

### Step 8: Return the result
- [x] Return a dict with keys "decision", "decided_by", and "checks" (the list of three check dicts in order)
