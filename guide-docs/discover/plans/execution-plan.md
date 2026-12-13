# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. The new code will:

- Define an empty Pydantic model `GetMyExpenseClaimsInput` with no fields to validate that the tool receives no arguments.
- Declare the tool function `get_my_expense_claims` with the `@mcp.tool()` decorator.
- Write a docstring describing what the tool returns: a JSON list of expense claims with 8 fields (claim_id, employee_id, expense_date in YYYY-MM-DD format, vendor, category, amount in rupees as an integer, status, decided_by, submitted_on in YYYY-MM-DD format), and that it takes no input.
- Inside the function:
  - Read `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`.
  - If `asker_id` is None, raise a `ValueError` with a message that says "No asker provided".
  - Open and read `data/expense_claims.csv` using Python's `csv.DictReader`.
  - Filter rows where `employee_id` matches `asker_id`.
  - Sort the filtered claims by `submitted_on` descending (newest first).
  - Convert numeric fields: parse `amount` as an integer.
  - Return the list as JSON using `json.dumps()`.
  - Log the call to stderr using `logger.info()`.

No other files will be modified. The locked test file `tests/test_module3a.py` stays unchanged.

## Tests to Write

No new test files. The module uses the seven existing tests in `tests/test_module3a.py`:

1. `test_the_tool_exists` — verifies the tool is registered.
2. `test_an_employee_sees_only_their_own_claims` — E017 sees only EXP-0033.
3. `test_claims_come_newest_first` — E012's claims are ordered EXP-0031, EXP-0027.
4. `test_each_claim_has_the_described_fields` — all 8 fields present, date format correct.
5. `test_the_tool_takes_no_inputs` — the input schema has no properties.
6. `test_a_call_with_no_asker_is_refused` — missing asker_id returns an error.
7. `test_an_unknown_employee_gets_no_claims` — E999 gets an empty list.

After code changes, run:
- `uv run pytest tests/test_module3a.py` to verify all tests pass.
- `uv run tools_check.py --as E017` to manually verify only EXP-0033 is returned.
- `uv run tools_check.py --as E012` to manually verify only E012's claims are returned.
- `uv run check.py` to verify code quality and guardrails.

## What Will Not Be Done

- No changes to `mcp_runtime.py`, `handler.py`, or the chat page. Part 3b (later) will integrate this tool into the agent's decision-making.
- No validation of date formats or CSV data quality. The synthetic data is trusted as-is.
- No pagination, filtering by date range, or search by vendor. The tool returns all of the employee's claims, full stop.
- No caching of CSV data. Each call reads the file fresh (acceptable for a small dataset and a learning module).
