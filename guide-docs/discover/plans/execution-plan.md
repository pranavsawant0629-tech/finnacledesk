# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py`
Fill in the `decide_claim()` function body. The docstring and function signature stay unchanged. The implementation will:
- Build a set of (normalized_vendor, date) tuples from `earlier_claims` for fast duplicate lookup
- Run three checks in order: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate)
- Return the decision dict with the appropriate decision, decided_by, and checks list

**Why only this file:** The given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`) already work and orchestrate the full flow. The locked test file (`tests/test_module4.py`) defines the contract. Our job is to implement the business logic in the one empty function.

## Tests to Run

1. **`uv run pytest tests/test_module4.py`** — The 11 locked tests that verify the three rules work correctly
2. **`uv run pytest`** — All project tests, ensuring earlier modules still pass
3. **`uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`** — End-to-end test through the chat API that RC-14 (₹1,800, Udupi Corner, 2026-12-08) is approved for E012 (grade 3, limit ₹2,500)
4. **`uv run check.py`** — Linting and type checking

## What We Will Not Do

- Change the locked test file `tests/test_module4.py`
- Modify any of the given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`)
- Add AI calls, file I/O, database queries, or clock access inside `decide_claim()`
- Add extra features beyond the three rules (FIN-001, FIN-003, FIN-008)

This keeps the scope tight: one function, three rules, pure Python.
