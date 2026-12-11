# Module 5: Code Generation Plan

## Step 1: Add imports
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib`
- [x] Add `import re` for validating token format

## Step 2: Implement sign()
- [x] Remove the `NotImplementedError`
- [x] Create HMAC using `hmac.new(key, payload.encode("utf-8"), hashlib.sha256)`
- [x] Return `.hexdigest()` to get 64 lowercase hex characters

## Step 3: Implement make_token()
- [x] Remove the `NotImplementedError`
- [x] Build payload as `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return `f"{payload}.{signature}"`

## Step 4: Implement check_token()
- [x] Remove the `NotImplementedError`
- [x] Split token by dots, check there are exactly 4 parts
- [x] Extract claim_id, decision, expiry_str, given_signature from parts
- [x] Validate claim_id matches pattern `EXP-\d+` using regex
- [x] Validate decision is exactly `"approve"` or `"reject"`
- [x] Validate expiry_str is 1-12 digits
- [x] Validate given_signature is exactly 64 hex characters
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Convert expiry_str to int
- [x] Compute expected signature by calling `sign(f"{claim_id}.{decision}.{expiry_str}", key)`
- [x] Compare signatures using `hmac.compare_digest(expected_signature, given_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check if now >= expiry (at or after means expired)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 5: Implement record_decision()
- [x] Remove the `NotImplementedError`
- [x] Execute one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters `(new_status, claim_id)`
- [x] Check `cursor.rowcount`
- [x] Return `True` if rowcount is 1 (first click), `False` if 0 (already decided)
- [x] Do NOT call `conn.commit()` - the caller manages the transaction

## Step 6: Run tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all pass
- [x] Run `uv run pytest` and verify all tests pass
- [x] Run `uv run check.py` and verify all checks pass

