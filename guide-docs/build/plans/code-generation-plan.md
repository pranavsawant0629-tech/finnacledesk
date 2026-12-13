# Module 4: Code Generation Plan

## Steps to Implement decide_claim()

- [x] **Step 1: Parse and normalize the claim data**
  - Convert `expense_date` from string to `datetime.date` using `date.fromisoformat()`
  - Normalize the claim's vendor name: lowercase and collapse whitespace with `" ".join(claim["vendor"].split()).lower()`

- [x] **Step 2: Build the duplicate detection set**
  - Create a set of (normalized_vendor, expense_date_as_date) tuples from `earlier_claims`
  - Each earlier claim's vendor is normalized the same way, and its expense_date is parsed to a date object
  - This set is built once, making each duplicate check O(1)

- [x] **Step 3: Check FIN-001 (meal limit)**
  - Look up the employee's grade in `rules["meal_limit"]`
  - If the grade is not found (empty string or missing key), record check as failed
  - If found, compare `claim["amount"]` <= limit
  - Build the check dict with rule_id "FIN-001", name "Meal limit for grade", checked string with amount/limit/grade, and passed boolean

- [x] **Step 4: Check FIN-003 (deadline)**
  - Calculate age in days: `(today - expense_date).days`
  - Compare against `rules["max_age_days"]` (must be <= 30)
  - Build the check dict with rule_id "FIN-003", name "Expense within deadline", checked string with age and limit, and passed boolean

- [x] **Step 5: Check FIN-008 (duplicate)**
  - Check if `(normalized_vendor, expense_date)` is in the duplicate detection set
  - Build the check dict with rule_id "FIN-008", name "No duplicate claim", checked string describing the vendor/date pair, and passed boolean

- [x] **Step 6: Determine the decision and decided_by**
  - If FIN-008 failed (duplicate): decision "refused", decided_by "FIN-008"
  - Else if FIN-003 failed (past deadline): decision "refused", decided_by "FIN-003"
  - Else if FIN-001 failed (over limit or no limit): decision "manager_review", decided_by ""
  - Else all three passed: decision "approved", decided_by "AUTO-001"

- [x] **Step 7: Return the result dict**
  - Return `{"decision": decision, "decided_by": decided_by, "checks": [check_001, check_003, check_008]}`
  - Checks must be in the order FIN-001, FIN-003, FIN-008

- [x] **Step 8: Run tests and verify**
  - Run `uv run pytest tests/test_module4.py` and confirm all 11 tests pass
  - Run `uv run pytest` and confirm all project tests pass
  - Run the end-to-end test with RC-14 and confirm AUTO-001 approval
  - Run `uv run check.py` and confirm all checks pass
