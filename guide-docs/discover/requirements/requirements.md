# Module 4: Requirements

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review. The function applies three business rules in plain Python code with no AI calls, file access, or database queries. This ensures the decision cannot be manipulated by prompt injection or malicious text on receipts.

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The function checks if the claim amount is at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively, passed in via the `rules` dict. A claim exactly at the limit passes. If the grade is unknown (empty string or not in the rules), the claim goes to manager review because we cannot verify it's within limits.

**How tested:** Test claims at the limit (pass), one rupee over (manager review), and with unknown grades (manager review).

### FR2: Check the 30-day deadline (FIN-003)
The function checks if the expense date is at most `max_age_days` old (30 days from the rules). It compares dates as `datetime.date` objects by subtracting `expense_date` from `today` and checking that the difference in days is at most 30. An expense 30 days old passes; 31 days old is refused with decided_by "FIN-003".

**How tested:** Test claims exactly 30 days old (pass) and 31 days old (refused with FIN-003).

### FR3: Detect duplicates (FIN-008)
The function refuses a claim if an earlier claim from the same employee has the same vendor and expense date. Vendor matching ignores capitals and extra spaces: "Cafe  Aroma" matches "CAFE AROMA". The function builds a set of (normalized_vendor, date) tuples once from `earlier_claims`, then checks the current claim with a single set lookup.

**How tested:** Test duplicate vendor and date (refused with FIN-008), same vendor on different date (pass), and that FIN-008 takes priority over FIN-003 when both fail.

### FR4: Return structured decision
The function returns a dict with three fields:
- `decision`: "approved" (all three rules pass), "refused" (FIN-008 or FIN-003 fails), or "manager_review" (FIN-001 fails or grade unknown)
- `decided_by`: "AUTO-001" for approved, "FIN-008" or "FIN-003" for refused (FIN-008 takes priority if both fail), or "" for manager review
- `checks`: a list of three dicts, one per rule in order [FIN-001, FIN-003, FIN-008], each with `rule_id`, `name`, `checked` (a human-readable string describing what was compared), and `passed` (boolean)

**How tested:** Verify the structure and content of the returned dict in all test cases.

## Guardrails

**G1: Pure function with no side effects**  
The function must not read files, query databases, call APIs, or access the system clock. All inputs arrive as arguments. This makes the function easy to test and impossible to manipulate with external data.

**Enforced by:** Function signature takes all needed data as arguments; no imports of file I/O, database, or network libraries; tests run with no setup.

**G2: Fail safe to manager review**  
Any ambiguous or unverifiable situation must go to "manager_review", never to "approved". Examples: unknown grade, grade not in the rules, amount over the limit. Only claims that clearly pass all three rules are approved.

**Enforced by:** Code structure checks for the grade in `rules["meal_limit"]` before approving; test cases verify that edge cases go to manager review.

**G3: Duplicate detection cannot be bypassed with text tricks**  
Vendor names are normalized to lowercase with collapsed whitespace before comparison. This prevents "Cafe Aroma", "CAFE  AROMA", and "cafe aroma" from being treated as different vendors.

**Enforced by:** Normalization uses `" ".join(vendor.split())` and `.lower()` on both the claim and earlier claims; test verifies "Cafe  Aroma " matches "CAFE AROMA".

## How Requirements Will Be Tested

- `uv run pytest tests/test_module4.py` passes all 11 locked tests
- `uv run pytest` passes all project tests including earlier modules
- `uv run ask.py --receipt receipts/RC-14.png --as E012` followed by `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)"
- `uv run check.py` passes (linting and type checks)
