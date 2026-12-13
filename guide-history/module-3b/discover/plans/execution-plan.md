# Execution Plan: Module 3b - Guard and Agent

## Files to Add or Change

### 1. `guard.py` (change)
**Current state:** Contains empty `refusal_for()` function that raises NotImplementedError.

**Changes:**
- Import `re` for pattern matching
- Implement `refusal_for(text, asker_id)`:
  - Use regex `[Ee]\d{3}` to find all staff IDs in the text
  - Check each found ID against the asker's ID (case-insensitive comparison)
  - If any ID doesn't match the asker's, return `{"title": "...", "reason": "..."}`
  - Otherwise return None

**Why this order:** The guard is simpler (one function, no async, no state) and must be working before we can test the agent through the handler.

### 2. `agent.py` (change)
**Current state:** Contains empty `answer()` function that raises NotImplementedError.

**Changes:**
- Import LangGraph components: `StateGraph`, `END`
- Import typing for state structure: `TypedDict` or use plain dict with type hints
- Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- Define the state structure with keys: `conversation`, `steps`, `ai_calls`, token counts, `tool_results`, `reply`, `session`, `asker_id`, `tools`
- Implement `model_step(state)`:
  - Call `call_model()` with the conversation and tools
  - Append the model's Content to the conversation
  - Increment `ai_calls`
  - Add token counts to state totals
  - Append an `ai_step()` to the steps list
  - If the model provided text, store it in `reply`
  - Return the updated state
- Implement `tool_step(state)`:
  - For each tool call from the last AI response, call `call_tool()`
  - Store each result in `tool_results` list
  - Append a `tool_step()` to the steps list for each tool
  - Create a tool reply message with `tool_reply()` and append to conversation
  - Return the updated state
- Implement `should_continue(state)`:
  - If `ai_calls >= MAX_AI_CALLS`, return `END`
  - If the last AI response requested tools (non-empty tool_calls), return `"tools"`
  - Otherwise return `END`
- Build the graph:
  - Create StateGraph
  - Add nodes: `"model"` and `"tools"`
  - Set `"model"` as entry point
  - Add conditional edge from `"model"` using `should_continue`
  - Add edge from `"tools"` back to `"model"`
  - Compile the graph
- Implement `answer(session, text, asker_id)`:
  - Get tools list with `list_tools(session)`
  - Initialize state with the user's message and empty accumulators
  - Run the graph with `invoke()`
  - Extract and return the required dict from final state

**Why this order:** The agent depends on the guard being complete (since `handler.py` calls both), but the agent is the main deliverable and needs careful testing.

## Tests to Write

No new test files. All tests are in the locked `tests/test_module3b.py`. I will run:
1. `uv run pytest tests/test_module3b.py` for unit tests
2. Manual tests with `ask.py` for end-to-end verification

## What I Will Not Do

- **Conversation memory across messages:** Each message starts fresh. The full build adds memory in the handler.
- **Questions back to the user:** The agent doesn't ask follow-up questions; it uses tools or says it can't answer.
- **YAML allow-list:** No configuration file for allowed staff IDs. The guard uses code logic only.
- **Custom error messages for the 4-call limit:** When the limit is hit, the agent returns whatever text it has (possibly empty), not a special "limit reached" message.
- **Streaming responses:** The agent returns a complete answer, not a stream.
- **Modifying any given files:** `model_tools.py`, `mcp_runtime.py`, `handler.py`, and the test file remain unchanged.

## Execution Order Summary

1. Implement `guard.refusal_for()` in `guard.py`
2. Implement the state structure, steps, routing function, and `answer()` in `agent.py`
3. Run pytest to verify unit tests pass
4. Run manual ask.py tests to verify end-to-end behavior
5. Run check.py to verify code quality
