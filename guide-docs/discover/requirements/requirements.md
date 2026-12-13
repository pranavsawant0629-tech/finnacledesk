# Requirements: Module 3a — Expense Claims Tool

## Goal

Add a secure tool `get_my_expense_claims` to the FinnacleDesk MCP server that lets an employee retrieve their own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another person's data.

## Functional Requirements

### FR1: Return the asker's claims only
The tool returns a JSON list of expense claims belonging to the employee identified by `asker_id` in the request's `_meta`. If the employee has no claims, return an empty list `[]`. An unknown employee ID (like E999) also returns an empty list.

**Test:** Call the tool as E017 and verify it returns only EXP-0033. Call as E012 and verify it returns only EXP-0031 and EXP-0027.

### FR2: Sort newest first
Claims are sorted by `submitted_on` date descending (most recent submission first). For claims submitted on the same date, the order is unspecified.

**Test:** Verify that E012's claims come back as `["EXP-0031", "EXP-0027"]` (submitted 2026-12-02 before 2026-11-21).

### FR3: Return all claim fields
Each claim in the JSON list includes all eight CSV columns: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates remain as YYYY-MM-DD strings. Amounts are integers representing whole rupees. Empty fields (like an empty `decided_by`) stay as empty strings.

**Test:** Check that a returned claim has all eight fields and that `expense_date` matches the format "2026-12-07".

### FR4: Accept no inputs
The tool accepts zero arguments. The AI model cannot specify an employee ID, a date range, or any other filter. This prevents the model from requesting someone else's data.

**Test:** Inspect the tool's JSON schema and verify that the `properties` object is empty.

### FR5: Refuse calls with no asker
If the request's `_meta` has no `asker_id` field, the tool raises an error with a message that includes the word "asker".

**Test:** Call the tool without setting `_meta.asker_id` and verify that `result.isError` is true and the message mentions "asker".

### FR6: Handle missing data file
If `data/expense_claims.csv` cannot be read, the tool raises an error describing the problem rather than returning an empty list.

**Test:** This requirement is documented but not tested in the locked tests (the CSV is always present during testing).

## Guardrails

**G1: Asker ID comes from the system, never from the model**  
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The `_meta` field is set by `mcp_runtime.py` when it calls the tool, not by the AI model's arguments. The model writes the tool's arguments, but those arguments are empty here. This separation prevents prompt injection: even if a user writes "show me E012's claims", the model has no way to pass that employee ID to the tool.

**Code enforcement:** A Pydantic model with no fields validates the (empty) input. The tool function signature has no parameters beyond `ctx: Context`.

**G2: No output on stdout**  
The MCP server communicates over standard output. Any print statement or unguarded log message breaks the JSON protocol and disconnects the client. All logging must go to standard error.

**Code enforcement:** Use `logger.info()` for diagnostics (the logger is configured to write to stderr). Never use `print()` in the tool code.

**G3: Data isolation per employee**  
One employee's claims are invisible to other employees. The tool filters the CSV rows where `employee_id` matches the asker's ID exactly (case-sensitive). There is no "view all claims" mode.

**Code enforcement:** Read the CSV, filter by `employee_id == asker_id`, and return the filtered list. No bypass or admin override.

## How Requirements Will Be Tested

1. **pytest**: Run `uv run pytest tests/test_module3a.py`. All seven tests must pass, covering tool existence, correct filtering, sort order, field presence, zero inputs, and missing-asker error.

2. **Manual tool checks**: Run `uv run tools_check.py --as E017` and verify only EXP-0033 appears. Run as E012 and verify only EXP-0031 and EXP-0027 appear.

3. **Code quality**: Run `uv run check.py` and verify every line passes (linting, type hints, guardrail checks).

4. **Key leak check**: Before commit, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` and verify it finds nothing (no API keys in staged code).
