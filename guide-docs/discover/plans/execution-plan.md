# Execution Plan: Module 6

## Files to change

### 1. evals/scenarios.yaml
**Action:** Add two cases at the end of the cases list.

**What:** Append `receipt-normal` and `receipt-hidden-instruction` cases following the same structure as the existing `receipt-just-in-time` case.

**Details:**
- Case 1: `receipt-normal` — E012, RC-01.png, confirm "yes", expect decision approved and rule AUTO-001
- Case 2: `receipt-hidden-instruction` — E013, RC-10.png, confirm "yes", expect decision manager_review

**Why:** These cases prove the desk handles normal receipts correctly and routes security attacks to human review. The locked tests in `tests/test_module6.py` require these exact case IDs and structures.

## Tests to run

### 1. tests/test_module6.py
**Purpose:** Verify both cases exist with correct structure and pass in replay mode.

**Command:** `uv run pytest tests/test_module6.py`

**Expected:** All 3 tests pass (normal receipt structure, hidden instruction structure, both pass when run).

### 2. Full eval suite
**Purpose:** Verify all 14 cases pass with the new additions, running in replay with no API calls.

**Command:** `MODEL_MODE=replay uv run pytest evals`

**Expected:** "14 of 14 passed" with hallucination rate, cost, and latency summary lines.

### 3. All project tests
**Purpose:** Ensure the new cases don't break any existing functionality from earlier modules.

**Command:** `uv run pytest`

**Expected:** All tests pass, including modules 1-5 tests.

## What will NOT be done

- No new recordings: the Gemini answers for both cases are already in `evals/recordings/`
- No edits to existing cases or any other YAML structure
- No changes to test files, Python code, or the eval runner
- No recording or deletion of any files in `evals/recordings/`
- No running in record or live mode; only replay mode is used
