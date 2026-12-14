# Module 5: Requirement Verification Questions

## Question 1: Error handling in record_decision()
If the database UPDATE raises an exception (network issue, constraint violation, locked database), should `record_decision()` let the exception bubble up to the caller, or catch it and return False?

**Options:**
- A. Let the exception bubble up (the caller sees the real error and can retry or log it)
- B. Catch all exceptions and return False (simpler for the caller, but hides what went wrong)
- C. Catch only specific exceptions like sqlite3.OperationalError and let others bubble up
- D. Other (please describe)

**Recommended:** A
**Reason:** The caller (`approvals.py`) already manages the transaction and can handle exceptions properly; hiding errors makes debugging harder.

[Answer]: A

---

## Question 2: Validation strictness in check_token()
The docstring says claim IDs "look like EXP-0035". Should `check_token()` validate the exact pattern (EXP- followed by digits), or just check that it's not empty and doesn't contain dots?

**Options:**
- A. Validate the exact pattern EXP-\d+ using a regex
- B. Only check it's not empty and has no dots (less strict, allows future ID formats)
- C. Accept any non-empty string (most permissive)
- D. Other (please describe)

**Recommended:** A
**Reason:** The tests use EXP-0035, and strict validation catches malformed tokens early; if the format changes later, we update one place.

[Answer]: A

---

## Question 3: Decision validation in check_token()
Should `check_token()` validate that the decision is exactly "approve" or "reject", or accept any string?

**Options:**
- A. Validate that decision is exactly "approve" or "reject"
- B. Accept any non-empty string (more flexible for future decision types)
- C. Only check it's not empty
- D. Other (please describe)

**Recommended:** A
**Reason:** The token docstring says "decision (approve or reject)"; only these two values are valid, and strict validation prevents bugs.

[Answer]: A

---

## Assumptions

1. **Expiry validation**: An expiry timestamp at or after the link's expiry time is treated as expired (the test confirms `check_token(make_token(..., NOW), KEY, NOW)[0] == "expired"`).

2. **Signature case**: The signature is always lowercase hex (the tests check this, and `hashlib.hexdigest()` returns lowercase by default).

3. **Token splitting**: A valid token has exactly four parts separated by dots; any other count makes it invalid.

4. **Empty strings**: An empty or whitespace-only token is invalid (the tests include "" and "nonsense").

5. **Thread safety**: `record_decision()` relies on SQLite's row-level locking and the WHERE clause to handle concurrent clicks; no additional locks are needed.
