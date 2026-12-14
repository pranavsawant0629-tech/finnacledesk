# Module 5: Code Generation Plan

## Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` modules at the top of links.py
- [x] Implement `sign(payload: str, key: bytes) -> str`
  - [x] Encode payload as UTF-8
  - [x] Create HMAC-SHA256: `hmac.new(key, payload_bytes, hashlib.sha256)`
  - [x] Return hexdigest (64 lowercase hex characters)
- [ ] Verify: test_the_signature_is_hmac_sha256_in_hex passes

## Step 2: Implement make_token()
- [x] Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
  - [x] Build payload: `f"{claim_id}.{decision}.{expires_at}"`
  - [x] Call `sign(payload, key)` to get signature
  - [x] Return `f"{payload}.{signature}"`
- [ ] Verify: test_a_good_link_works passes

## Step 3: Implement check_token()
- [x] Import `re` module for regex pattern matching
- [x] Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`
  - [x] Handle empty or malformed tokens: return `("invalid", "", "")`
  - [x] Split token by dots, verify exactly 4 parts
  - [x] Extract claim_id, decision, expiry_str, provided_signature
  - [x] Validate claim_id matches pattern `EXP-\d+` using regex
  - [x] Validate decision is exactly "approve" or "reject"
  - [x] Validate expiry_str is all digits
  - [x] Validate provided_signature is exactly 64 lowercase hex characters
  - [x] If any validation fails, return `("invalid", "", "")`
  - [x] Recalculate expected signature: `sign(f"{claim_id}.{decision}.{expiry_str}", key)`
  - [x] Compare signatures using `hmac.compare_digest(provided_signature, expected_signature)`
  - [x] If signatures don't match, return `("invalid", "", "")`
  - [x] Convert expiry_str to int and check if `now >= expiry`: return `("expired", claim_id, decision)`
  - [x] Otherwise return `("ok", claim_id, decision)`
- [ ] Verify: test_a_changed_letter_is_refused, test_a_link_signed_with_another_key_is_refused, test_a_badly_formed_token_is_refused, test_an_expired_link_is_refused all pass

## Step 4: Implement record_decision()
- [x] Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`
  - [x] Execute UPDATE with WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
  - [x] Get row count from cursor.rowcount
  - [x] Return `True` if rowcount == 1 (first click), `False` otherwise
  - [x] Do NOT call conn.commit()
- [ ] Verify: test_the_first_click_records_the_decision, test_a_second_click_changes_nothing, test_a_claim_that_is_not_waiting_is_never_changed all pass

## Step 5: Run all module 5 tests
- [x] Run `uv run pytest tests/test_module5.py -v`
- [x] Verify all 10 tests pass

## Step 6: Run all project tests
- [x] Run `uv run pytest`
- [x] Verify all tests from earlier modules still pass

## Step 7: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify all checks pass

## Step 8: Test with terminal commands
- [x] Run `uv run approvals.py list` to see waiting claims with links (file RC-10 as E013 if needed)
- [x] Copy an Approve link from the output
- [x] Run `uv run approvals.py decide "<approve link>"` - should print "Decision recorded: approved"
- [x] Run the same command again - should print "Decision already recorded"
