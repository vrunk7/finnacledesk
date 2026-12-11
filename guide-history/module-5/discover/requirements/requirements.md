# Module 5: Requirements for signed links and "first click wins"

## Goal
Implement four functions in `links.py` to create and validate signed Approve/Reject links for the manager, and to record the manager's decision exactly once. A link cannot be forged (HMAC-SHA256 signature), and only the first click counts (guarded UPDATE).

## Functional requirements

### FR-1: Create an HMAC-SHA256 signature (sign)
The `sign()` function takes a payload string and a key (bytes), and returns the HMAC-SHA256 signature as 64 lowercase hexadecimal characters. The payload is encoded as UTF-8 before signing.

**How tested:** Test with the exact payload and key from the test: `sign("EXP-0035.approve.1800172800", KEY)` returns the expected 64-character hex string. Test that different payloads and different keys produce different signatures.

### FR-2: Build a signed token (make_token)
The `make_token()` function takes claim_id, decision, expires_at (Unix timestamp as int), and key, and returns a token in the form `claim_id.decision.expires_at.signature`. The signature is `sign()` of the first three parts joined with dots.

**How tested:** Test that `make_token("EXP-0035", "approve", LATER, KEY)` produces a token that starts with `"EXP-0035.approve."`, contains exactly three dots, and passes `check_token()`.

### FR-3: Validate a token (check_token)
The `check_token()` function takes a token, key, and current time (now), and returns a tuple `(outcome, claim_id, decision)`. It checks in order: (1) form (four parts separated by dots; claim_id matches `EXP-\d+`; decision is `approve` or `reject`; expiry is 1-12 digits; signature is exactly 64 hex characters), (2) signature (using `hmac.compare_digest`, never `==`), (3) expiry (now is at or after expiry means expired). Outcome is `"invalid"` (wrong form or signature), `"expired"` (now >= expiry), or `"ok"`. For invalid tokens, return `""` for claim_id and decision; for expired, return the claim_id and decision from the token.

**How tested:** Test a good link returns `"ok"`. Test that changing any character (in claim_id, decision, expiry, or signature) returns `"invalid"`. Test a different key returns `"invalid"`. Test malformed tokens (empty, too few parts, wrong decision word, non-hex signature) return `"invalid"`. Test a token at and after its expiry returns `"expired"` with claim_id and decision. Test that badly-formed tokens return `("invalid", "", "")` before attempting signature validation.

### FR-4: Record the first decision only (record_decision)
The `record_decision()` function takes a database connection, claim_id, and new_status (`"approved"` or `"rejected"`), and records the decision only if the claim is still waiting. It runs one UPDATE: `SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The UPDATE's row count says whether this click was first: return `True` if the row count is 1 (decision recorded), `False` if 0 (already decided or claim not waiting). The function does not commit; `approvals.py` manages the transaction.

**How tested:** Test that the first call with a waiting claim returns `True` and updates the status and decided_by. Test that a second call with a different decision returns `False` and changes nothing. Test that a claim not in `'manager_review'` status is never changed.

## Guardrails

### GR-1: Signatures cannot be forged
Every token carries an HMAC-SHA256 signature made with a secret key (32 random bytes in `data/approval.key`, created once and never logged or committed). Changing a single character in the claim_id, decision, or expiry breaks the signature. Signatures are compared with `hmac.compare_digest`, not `==`, so the time taken does not reveal how many characters matched (timing attack protection).

**Enforced by:** `sign()` uses `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`. `check_token()` computes the expected signature from the token's first three parts and compares it to the given signature with `hmac.compare_digest(expected, actual)`, returning `"invalid"` if they don't match. The key never appears in logs, test output, or git.

### GR-2: Only the first click counts
When two clicks arrive at the same moment (both Approve, or Approve then Reject), only the first one records a decision. The second changes nothing. This is enforced with one atomic UPDATE whose WHERE clause includes `status = 'manager_review'`. Two concurrent clicks both run the UPDATE, but only one finds a row with that status; the other's row count is 0.

**Enforced by:** `record_decision()` does not read the status first and then write. It runs one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'` and checks `cursor.rowcount`: 1 means this click was first, 0 means someone already decided. No race condition is possible. `approvals.py` runs the function inside `BEGIN IMMEDIATE; ... COMMIT`, ensuring the transaction is serialized.

### GR-3: Expired and invalid links are refused before reaching the database
An expired link returns `("expired", claim_id, decision)` and never calls `record_decision()`. A malformed or forged link returns `("invalid", "", "")`. Only a link with outcome `"ok"` reaches the database, so `record_decision()` doesn't check expiry or signature; it only enforces "first click wins."

**Enforced by:** `approvals.py`'s `decide()` function calls `check_token()` first, and only calls `record_decision()` if the outcome is `"ok"`. The order of checks in `check_token()` is form, signature, expiry, so an invalid token never attempts signature verification, and an expired token is refused even if its signature is correct.

## Summary (95 words)
Four functions in `links.py` create and validate signed manager decision links. `sign()` computes an HMAC-SHA256 signature (64 hex chars). `make_token()` builds a token with four dot-separated parts: claim_id, decision, expiry, and the signature of the first three. `check_token()` validates the form, signature (using `hmac.compare_digest` for timing-attack protection), and expiry, returning invalid, expired, or ok. `record_decision()` uses one guarded UPDATE to record the decision only if the claim is still waiting; the row count says whether this click was first.

