# Module 5: Requirement Verification Questions

## Assumptions I'm making

1. **Token format is fixed exactly as shown in the docstring**: `claim_id.decision.expiry.signature` where claim_id looks like `EXP-0035`, decision is exactly `approve` or `reject`, expiry is digits (Unix timestamp), and signature is exactly 64 lowercase hex characters.

2. **The signature payload is the first three parts joined with dots**: For token `EXP-0035.approve.1795755245.<sig>`, the payload to sign is the string `"EXP-0035.approve.1795755245"`.

3. **check_token() validates form before signature**: The function checks that all parts exist and have the right form (claim ID pattern, valid decision word, numeric expiry, 64 hex signature) before computing and comparing the signature, so malformed tokens are rejected as "invalid" without attempting signature verification.

4. **For expired tokens, check_token() still returns the claim_id and decision**: Even though the token is expired, the caller might need to know what claim and decision it was for (e.g., to show "This Approve link for EXP-0035 has expired"). The tests confirm this: `assert check_token(token, KEY, NOW) == ("expired", "EXP-0035", "reject")`.

5. **record_decision() receives the final status value**: The caller passes `"approved"` or `"rejected"` (not `"approve"`/`"reject"`), and `record_decision()` writes this to the `status` column and sets `decided_by = 'manager'`.

6. **The WHERE clause checks only status, not expiry**: `record_decision()` doesn't check whether the link has expired; `approvals.py` already called `check_token()` before calling `record_decision()`, so an expired token never reaches this function. The WHERE clause is `claim_id = ? AND status = 'manager_review'` only.

## Questions

Since the task, the docstrings, and the tests are complete and consistent, I don't have questions that would change what I build. The contract is clear:

- `sign()`: HMAC-SHA256 of a UTF-8 string, return 64 hex chars
- `make_token()`: join four parts with dots, signature is `sign()` of the first three
- `check_token()`: validate form, signature (with `hmac.compare_digest`), and expiry; return a tuple
- `record_decision()`: one UPDATE with two SET clauses and two WHERE conditions; return whether a row changed

If you see anything I should ask about or verify, please let me know. Otherwise I'll write the requirements next.

[Answer]: 1. Is a link valid at the exact moment it expires? Suggested answer: "No: at or after the expiry it is expired."

2. If a token is both badly formed and expired, which wins? Suggested answer: "Invalid wins: check the form and the signature before the expiry. Sign the first three parts joined by dots, and compare signatures with hmac.compare_digest, never ==."

3. Must the claim ID look like EXP- and digits? Suggested answer: "Yes."

4. What about an empty token? Suggested answer: "Return ('invalid', '', '')."

5. What happens to the transaction when the claim isn't waiting? Suggested answer: "record_decision() is one UPDATE with WHERE claim_id = ? AND status = 'manager_review', and the row count says whether it changed a row. No separate read first. approvals.py commits; record_decision() doesn't."

6. Should we add our own extra tests? Suggested answer: "No, the locked tests are enough. The secret key stays in data/approval.key; it is never printed, logged or committed."
