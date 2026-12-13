# Requirement Verification Questions for Module 3a

## Question 1: Empty result handling
When an employee has no expense claims in the CSV (like E999 from the test), what should the tool return?

A. An empty JSON list `[]`  
B. A JSON object with a message like `{"message": "No claims found"}`  
C. Raise an error saying "No claims found"  
D. Other (please describe)

**Recommended:** A — An empty JSON list `[]`  
**Why:** This matches standard API patterns where "no results" is an empty collection, not an error. The test expects this.

[Answer]:An empty "decided by" stays as an empty value.A — An empty JSON list `[]`

---

## Question 2: CSV error handling
If the expense_claims.csv file is missing or cannot be read, should the tool:

A. Raise an error that describes the problem  
B. Return an empty list  
C. Return a JSON error object  
D. Other (please describe)

**Recommended:** A — Raise an error that describes the problem  
**Why:** A missing data file is a system error, not a "no results" case. The desk should know something is broken.

[Answer]:A — Raise an error that describes the problem. Every column of data/expense_claims.csv is returned

---

## Question 3: Date parsing in CSV
The CSV has dates like "2026-12-07". Should the tool validate that these are real dates, or just pass them through as strings?

A. Validate and reject invalid dates  
B. Pass through as-is (the CSV is trusted)  
C. Parse and reformat to ensure YYYY-MM-DD  
D. Other (please describe)

**Recommended:** B — Pass through as-is  
**Why:** This is synthetic test data that's already well-formed. For a real system you'd validate, but that's not in scope here.

[Answer]:B — Pass through as-is . Dates stay as YYYY-MM-DD.

---

## Question 4: Amount field format
The CSV has amounts like "4200" (no decimal). Should the tool:

A. Keep them as integers in the JSON  
B. Convert to float and add ".00"  
C. Keep as integers and document that amounts are in whole rupees  
D. Other (please describe)

**Recommended:** C — Keep as integers and document that amounts are in whole rupees  
**Why:** The CSV has integers, the description will say "in rupees", and JSON handles integers natively.

[Answer]:C — Keep as integers and document that amounts are in whole rupees

---

## Question 5: Sort order for same-date claims
If an employee has two claims submitted on the same date, how should they be ordered?

A. By claim_id (EXP-0033 before EXP-0034)  
B. Keep the CSV order  
C. Doesn't matter, as long as newest date first  
D. Other (please describe)

**Recommended:** C — Doesn't matter, as long as newest date first  
**Why:** The requirement says "newest first" by date. The test only checks date order, not same-date ties.

[Answer]: C — Doesn't matter, as long as newest date first. Claims come newest first, by expense date

---

## Assumptions

1. **CSV structure is stable:** The columns in expense_claims.csv won't change during the module.

2. **Employee IDs are case-sensitive:** "E017" and "e017" are different employees (following Python and CSV conventions).

3. **The MCP server has permission to read data/:** The process can open `data/expense_claims.csv` relative to the project root.

4. **One sort field:** "Newest first" means sort by `submitted_on` descending, not by `expense_date`.

5. **All CSV fields go in the JSON:** The tool returns all 8 columns from the CSV for each matching claim.

Please answer the questions above and confirm or correct these assumptions.
