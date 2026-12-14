# Module 5: Requirements

## Goal
Implement four functions in `links.py` that create signed approval links for managers and record their decisions. Two guarantees are enforced in code: links cannot be forged or altered, and only the first decision counts when multiple clicks happen.

## Functional Requirements

### FR1: Create signed tokens (sign and make_token)
`sign(payload, key)` returns the HMAC-SHA256 signature of the payload as 64 lowercase hexadecimal characters. `make_token(claim_id, decision, expires_at, key)` builds a token in the format `claim_id.decision.expires_at.signature`, where the signature covers the first three parts joined by dots.

**Test:** `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex` and `::test_a_good_link_works` pass.

### FR2: Validate tokens securely (check_token)
`check_token(token, key, now)` validates the token's form (claim ID matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex characters), recalculates the signature and compares it with `hmac.compare_digest` (never `==`, to prevent timing attacks that reveal how much of a forged signature matched), then checks the expiry. Returns `("ok", claim_id, decision)` for a valid unexpired token, `("expired", claim_id, decision)` if `now >= expires_at`, or `("invalid", "", "")` for wrong form or signature.

**Test:** `uv run pytest tests/test_module5.py::test_a_changed_letter_is_refused`, `::test_a_link_signed_with_another_key_is_refused`, `::test_a_badly_formed_token_is_refused`, and `::test_an_expired_link_is_refused` pass.

### FR3: Record the first decision only (record_decision)
`record_decision(conn, claim_id, new_status)` executes one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count tells whether this click was first: 1 means the update succeeded (return True), 0 means another decision was already recorded (return False). No separate read-then-write, so two clicks at the same moment don't both see "waiting". The function does not commit; `approvals.py` manages the transaction.

**Test:** `uv run pytest tests/test_module5.py::test_the_first_click_records_the_decision`, `::test_a_second_click_changes_nothing`, and `::test_a_claim_that_is_not_waiting_is_never_changed` pass.

## Guardrails

### G1: Links cannot be forged
The HMAC-SHA256 signature is computed with a secret key (32 bytes in `data/approval.key`, created by `approvals.py` and already in `.gitignore`). Changing a single character in the claim ID, decision or expiry breaks the signature. The key is never printed, logged or committed.

**Enforced by:** `sign()` uses `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`. `check_token()` recalculates the signature and compares with `hmac.compare_digest()`, which takes constant time regardless of where the difference is, preventing timing attacks.

**Test:** `uv run pytest tests/test_module5.py::test_a_changed_letter_is_refused` and `::test_a_link_signed_with_another_key_is_refused` confirm altered tokens are refused.

### G2: Only the first decision counts
Once a manager clicks Approve or Reject and presses Confirm, a second click (even at the same moment) changes nothing. The claim's status moves from `manager_review` to `approved` or `rejected` exactly once.

**Enforced by:** `record_decision()` uses one UPDATE with `WHERE status = 'manager_review'` in the condition. SQLite's row-level locking ensures that if two UPDATEs for the same claim_id run concurrently, only one will find the row with `status = 'manager_review'` and return a row count of 1; the other will return 0 and roll back.

**Test:** `uv run pytest tests/test_module5.py::test_a_second_click_changes_nothing` calls `record_decision()` twice with different statuses and confirms the second returns False and the status stays as the first decision.

## Summary of Tests

All module 5 tests in `tests/test_module5.py` must pass:
- Signature format and correctness
- Good link validation
- Altered token detection (letter changed, different key, bad form, expired)
- First-click-wins behavior in `record_decision()`

Plus `uv run pytest` (all earlier modules' tests), `uv run check.py` (code quality), and the terminal commands (`uv run approvals.py list` and `decide`) showing real links and decision recording.
