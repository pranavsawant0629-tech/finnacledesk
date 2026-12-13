# Code Generation Plan: Module 3a

## Steps

- [x] **Step 1:** Define the empty input model
  - Add `GetMyExpenseClaimsInput` as a Pydantic `BaseModel` with no fields (empty class body or just `pass`).
  - This ensures the tool's input schema has no properties, so the AI model cannot pass any arguments.

- [x] **Step 2:** Declare the tool function with decorator and docstring
  - Add `@mcp.tool()` decorator above the function.
  - Define function: `def get_my_expense_claims(ctx: Context) -> str:`
  - Write the docstring for the AI model: describe that it returns a JSON list of the asker's expense claims, list all 8 fields with their formats (dates as YYYY-MM-DD, amounts as integers in rupees), and state clearly that the tool takes no input.

- [x] **Step 3:** Read and validate the asker ID
  - Inside the function, call `asker_id = asker_id_from(ctx)` to get who is asking (this uses the existing helper function).
  - If `asker_id` is `None`, raise `ValueError("No asker provided in request metadata")`.
  - Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`.

- [x] **Step 4:** Read and filter the CSV
  - Import `csv` at the top of the file.
  - Open `data/expense_claims.csv` with UTF-8 encoding.
  - Use `csv.DictReader` to read rows as dictionaries.
  - Filter rows where `row["employee_id"] == asker_id`.
  - Collect matching rows into a list.

- [x] **Step 5:** Sort by submitted_on descending
  - Sort the filtered list by the `submitted_on` field, newest first.
  - Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`.

- [x] **Step 6:** Convert amount to integer
  - For each claim, convert `claim["amount"]` from string to `int`.
  - Leave all other fields as strings (dates, vendor, category, status, etc. stay as-is).

- [x] **Step 7:** Return as JSON
  - Use `json.dumps(claims, ensure_ascii=False)` to serialize the list.
  - Return the JSON string from the function.

- [x] **Step 8:** Verify against the checklist
  - Confirm `getattr(ctx.request_context.meta, "asker_id", None)` is used (the helper function does this).
  - Confirm the Pydantic input model has no fields.
  - Confirm the docstring describes all fields, their formats, and states "no input".
  - Confirm no `print()` statements exist in the new code (only `logger.info()`).
  - Confirm `mcp` stays at version 1.30.0 in `pyproject.toml` (no changes to pyproject.toml).
