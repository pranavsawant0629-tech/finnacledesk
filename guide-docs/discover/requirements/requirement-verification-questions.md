# Module 4: Requirement Verification Questions

Please answer each question below. Mark your choice (A, B, C, D, or Other) in the `[Answer]:` line.

---

## Q1: Duplicate detection case-sensitivity and whitespace

When comparing vendor names for duplicates, how should we normalize them?

**A.** Convert to lowercase and collapse all whitespace to single spaces (so "Cafe  Aroma", "CAFE AROMA", "cafe aroma" all match)  
**B.** Convert to lowercase only, preserve multiple spaces  
**C.** Remove all whitespace completely  
**D.** Case-insensitive only, preserve spacing exactly

**Recommendation: A** — The task says "ignoring capitals and extra spaces", and the test shows "Cafe  Aroma " (with trailing space) matching "CAFE AROMA". Collapsing whitespace to single spaces and lowercasing handles both requirements cleanly.

[Answer]: A

---

## Q2: Date comparison for the 30-day deadline

The rule says "at most max_age_days old" and the test shows 30 days passes, 31 fails. How do we count?

**A.** expense_date + 30 days >= today (inclusive, so a 30-day-old expense filed on day 30 passes)  
**B.** today - expense_date <= 30 days  
**C.** Compare as (today - expense_date).days <= max_age_days  
**D.** Other (please describe)

**Recommendation: C** — This is the clearest way to compare dates: subtract to get a timedelta, extract the days count, and check against the limit. It matches the test expectations (30 passes, 31 fails).

[Answer]: A

---

## Q3: Multiple failures and decided_by priority

If a claim fails multiple rules, which decided_by do we return?

**A.** The first rule that failed in the order FIN-001, FIN-003, FIN-008  
**B.** FIN-008 (duplicate) if it fails, else FIN-003 (deadline), regardless of FIN-001  
**C.** The most severe failure  
**D.** Other (please describe)

**Recommendation: B** — The docstring says "refused...with decided_by 'FIN-008' if a duplicate, else 'FIN-003' if past the deadline", and the test `test_a_duplicate_wins_over_the_deadline` confirms FIN-008 takes priority. FIN-001 failures go to manager_review, not refused.

[Answer]: A

---

## Q4: Unknown or missing grade handling

What happens when the grade is an empty string or not in the meal_limit dictionary?

**A.** Return "manager_review" with decided_by ""  
**B.** Raise an exception  
**C.** Default to grade "1" limit  
**D.** Other (please describe)

**Recommendation: A** — The test `test_no_known_limit_for_the_grade_goes_to_the_manager` and the docstring both say this goes to manager_review. The docstring explicitly says "anything not clearly fine goes to a person, never to approval."

[Answer]: A

---

## Q5: Check result format details

What should each check's "checked" field contain?

**A.** A human-readable string describing what was compared (e.g., "₹2,600 against limit ₹2,500 for grade 3")  
**B.** Just the values without context  
**C.** A structured dict with separate fields  
**D.** Other (please describe)

**Recommendation: A** — The test `test_each_check_says_what_was_compared` verifies that `check["checked"]` is a truthy string, and the docstring says each check includes "checked": "<what was compared>". This should be descriptive enough for the student to understand what was tested.

[Answer]: A

---

## Q6: Duplicate detection set construction

The task says to build the set of (vendor, date) pairs once from earlier_claims. Should we:

**A.** Build a set of normalized tuples: {(normalized_vendor, expense_date_string), ...}  
**B.** Build a set of tuples with date objects: {(normalized_vendor, date_object), ...}  
**C.** Build a dict keyed by (vendor, date)  
**D.** Other (please describe)

**Recommendation: B** — Using date objects is safer because the docstring emphasizes "Compare dates as dates (datetime.date), never as text." Building a set of (normalized_vendor, date_object) tuples lets us check duplicates with a single `in` lookup.

[Answer]: A

---

## Assumptions

Based on the code, tests, and task description, I'm making these assumptions:

1. **All three checks always run and are recorded** — Even if FIN-001 fails and the claim goes to manager_review, all three checks (FIN-001, FIN-003, FIN-008) run and appear in the checks list. The tests verify all three are present.

2. **Date strings arrive in YYYY-MM-DD format** — The tests and existing code use this format, so we can safely parse them with `date.fromisoformat()`.

3. **The amount is always a valid number** — The tests pass int or float amounts, and the docstring says "amount (rupees, a number)". We can trust this.

4. **Earlier claims always have vendor and expense_date fields** — The given code and tests show these are always present in earlier_claims.

5. **Rule order for checks list** — The test `test_a_claim_that_passes_all_three_rules_is_approved` expects checks in the order [FIN-001, FIN-003, FIN-008]. We'll return them in that sequence.

If any of these assumptions are wrong, please let me know.
