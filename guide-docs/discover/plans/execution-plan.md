# Module 5: Execution Plan

## Files to change

### `links.py` - implement the four functions
1. Import `hmac` and `hashlib` at the top
2. Implement `sign()` - HMAC-SHA256, return hexdigest
3. Implement `make_token()` - join four parts with dots
4. Implement `check_token()` - validate form, signature, expiry; return tuple
5. Implement `record_decision()` - one UPDATE with WHERE clause, return bool

## Tests to run

1. `uv run pytest tests/test_module5.py` - the locked tests for this module
2. `uv run pytest` - all tests including earlier modules
3. `uv run approvals.py list` - show waiting claim with links (file RC-10 as E013 if none waiting)
4. `uv run approvals.py decide "<approve link>"` - test first click records, second changes nothing
5. `uv run check.py` - all code quality checks

## What I will not do

- I will not change any of the given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- I will not add extra test files (the locked tests are sufficient)
- I will not log, print, or commit the secret key
- I will not use `==` to compare signatures (must use `hmac.compare_digest`)
- I will not read status first then write (must use one guarded UPDATE)

## Order of work

1. Add imports (`hmac`, `hashlib`, `re` for pattern matching)
2. Implement `sign()` - smallest piece, test it first
3. Implement `make_token()` - builds on `sign()`
4. Implement `check_token()` - most complex, validate in order: form, signature, expiry
5. Implement `record_decision()` - database operation, one SQL statement
6. Run all tests and verification commands

