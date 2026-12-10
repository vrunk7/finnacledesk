"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: strip spaces, collapse internal spaces, uppercase."""
    return " ".join(vendor.split()).upper()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 2: Build the duplicate detection set
    earlier_set = set()
    for earlier in earlier_claims:
        normalized = _normalize_vendor(earlier["vendor"])
        earlier_set.add((normalized, earlier["expense_date"]))
    
    # Step 3: Parse the expense date
    try:
        expense_date = date.fromisoformat(claim["expense_date"])
    except (ValueError, TypeError, KeyError):
        # Unparseable date goes to manager review
        return {
            "decision": "manager_review",
            "decided_by": "",
            "checks": [
                {"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "unable to verify (invalid data)", "passed": False},
                {"rule_id": "FIN-003", "name": "Within deadline", "checked": "unable to verify (invalid date)", "passed": False},
                {"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "unable to verify (invalid data)", "passed": False},
            ]
        }
    
    # Step 4: Check FIN-001 (meal limit)
    grade = claim.get("grade", "").strip()
    meal_limits = rules["meal_limit"]
    amount = claim["amount"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no meal limit defined"
    
    fin001 = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 5: Check FIN-003 (deadline)
    max_age_days = rules["max_age_days"]
    days_old = (today - expense_date).days
    fin003_passed = days_old <= max_age_days
    fin003 = {
        "rule_id": "FIN-003",
        "name": "Within deadline",
        "checked": f"{days_old} days old, limit is {max_age_days} days",
        "passed": fin003_passed
    }
    
    # Step 6: Check FIN-008 (duplicate)
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in earlier_set
    fin008 = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']}",
        "passed": not is_duplicate
    }
    
    checks = [fin001, fin003, fin008]
    
    # Step 7: Determine the decision and decided_by
    if not fin008["passed"]:
        # Duplicate wins over everything
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003["passed"]:
        # Too old, second priority
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001["passed"]:
        # All three passed
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed (over limit or no limit known)
        decision = "manager_review"
        decided_by = ""
    
    # Step 8: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
