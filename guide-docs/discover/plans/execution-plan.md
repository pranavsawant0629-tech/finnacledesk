# Module 5: Execution Plan

## Files to Change

### 1. links.py
Fill in the four functions in order:

1. **sign()** - Implement HMAC-SHA256 signature generation
2. **make_token()** - Build the four-part token using sign()
3. **check_token()** - Validate token form, verify signature with hmac.compare_digest, check expiry
4. **record_decision()** - Execute the guarded UPDATE and return whether this was the first click

No other files will be changed. The given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`) remain as they are.

## Tests to Write

No new test files. The module uses the locked tests in `tests/test_module5.py`, which test:
- Signature correctness and format
- Token creation and validation
- Altered token detection (changed character, wrong key, bad form, expired)
- First-click-wins behavior in record_decision()

## Verification Steps

After implementing the four functions:

1. **Run module 5 tests**: `uv run pytest tests/test_module5.py` - must pass all 10 tests
2. **Run all tests**: `uv run pytest` - must pass all earlier modules' tests
3. **List waiting claims**: `uv run approvals.py list` - must show Sneha's RC-10 (or file it first if none waiting)
4. **Decide a claim**: `uv run approvals.py decide "<approve link>"` - must print "Decision recorded: approved", then "Decision already recorded" on second run
5. **Code quality**: `uv run check.py` - must pass every line

## What This Module Will Not Do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add new tests (the locked tests are complete)
- Modify the database schema or add new tables
- Change how `approvals.py` manages transactions or the secret key
- Add logging, error messages, or UI changes (those are handled by the given files)

## Work Summary

One deliverable: four functions in `links.py` that create and validate signed tokens and record the manager's first decision only. The implementation uses Python's `hmac` and `hashlib` modules for secure signature comparison and a single guarded SQL UPDATE for race-free decision recording.
