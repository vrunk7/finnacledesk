# Requirements Verification Questions: Module 3a

## Question 1: Empty result handling
When an employee has no claims (like E999 or a new employee), what should the tool return?

**Options:**
A. An empty list `[]`  
B. A message like `{"message": "No claims found"}`  
C. Raise an error saying no claims exist  
D. Other (please describe)

**Recommended:** A — An empty list `[]`. This is the simplest for the AI model to work with and matches how search results work (zero results = empty list, not an error).

[Answer]: A

---

## Question 2: Error message specificity
When a call has no asker_id in the metadata, how specific should the error message be?

**Options:**
A. Generic: "Missing required context"  
B. Specific: "Missing asker_id in request metadata"  
C. User-facing: "Cannot determine who is asking"  
D. Other (please describe)

**Recommended:** B — "Missing asker_id in request metadata". This is a system error that only developers and the test suite will see, so being specific helps debugging.

[Answer]: B

---

## Question 3: Date field format in CSV
The CSV has dates like "2026-12-07". Should the tool validate that these parse correctly, or just pass them through as-is?

**Options:**
A. Pass through as-is (trust the CSV)  
B. Parse and re-format to ensure YYYY-MM-DD  
C. Validate format and raise an error if invalid  
D. Other (please describe)

**Recommended:** A — Pass through as-is. The CSV is synthetic test data under our control, and adding parsing adds complexity without benefit for this learning module.

[Answer]: A

---

## Question 4: Logging detail level
What should be logged when the tool is called?

**Options:**
A. Just the asker_id: "get_my_expense_claims called by E017"  
B. Asker and result count: "get_my_expense_claims called by E017, returning 1 claim"  
C. No logging (the tool is simple enough)  
D. Other (please describe)

**Recommended:** A — Just the asker_id, following the pattern already in `search_handbook`. Logging who called what helps audit access to private data.

[Answer]: A

---

## Question 5: Sorting within same expense date
If two claims have the same `expense_date`, what order should they appear?

**Options:**
A. By claim_id descending (EXP-0033 before EXP-0027)  
B. By submitted_on descending (most recent submission first)  
C. Order doesn't matter for same expense date  
D. Other (please describe)

**Recommended:** C — Order doesn't matter. The requirement is "newest first" by expense date. If two expenses happened the same day, their relative order is unimportant for the user's question ("What are my recent expenses?").

[Answer]: B

---

## Assumptions

1. **CSV location and format:** The files `data/expense_claims.csv` and `data/employees.csv` exist and have the columns shown in the files I read. The tool will fail fast if the file is missing or malformed.

2. **Field types:** All fields in the CSV will be returned as strings in the JSON output, matching how they appear in the file. No type conversion (amount stays as "650", not 650).

3. **Status values:** The `status` field can be "approved" or "pending" (or other values). The tool returns all claims regardless of status—it's up to the AI model or the user to filter by status if needed.

4. **Decided_by field:** This can be empty (for pending claims). The tool will return it as an empty string if that's what's in the CSV.

5. **Employee existence:** If an employee_id doesn't exist in `employees.csv`, we don't check that—we just return whatever claims match that ID in `expense_claims.csv` (which will be none for E999).

6. **No pagination:** All claims for the employee are returned in one call. If an employee had 1000 claims, they'd all come back. This is acceptable for a learning module with synthetic data.
