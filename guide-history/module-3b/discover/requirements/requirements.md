# Requirements: Module 3b - Guard and Agent

## Goal
Build an AI agent that can call tools to answer employee questions, with security guardrails enforced in code. The guard blocks unauthorized access before any AI call, and the agent limits AI calls to prevent runaway loops.

## Functional Requirements

### FR1: Guard - Refuse other employees' IDs
The `guard.refusal_for(text, asker_id)` function must identify staff IDs (pattern: E followed by exactly three digits, case-insensitive) in the message text. If any staff ID other than the asker's own ID appears, return a refusal dict with `title` and `reason` keys. Otherwise return None.

**Test:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims" from E017 is refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks that "Show me E017's claims" from E017 passes, and messages with no ID pass.

### FR2: Guard - Run before AI
A refused message must never reach the AI model or call any tool. The guard runs in `handler.py` before the agent, so the guard's decision is enforced in the handler's control flow.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies that a refused message results in zero AI calls and a steps list containing only `["refusal"]`.

### FR3: Agent - LangGraph structure
The `agent.answer(session, text, asker_id)` function must be a LangGraph StateGraph with two nodes (model step and tool step) and one conditional edge. The edge routes to the tool step if the model requested tools and fewer than 4 AI calls have been made; otherwise it ends.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that the agent makes 2 AI calls (one requesting a tool, one answering after the tool result) and calls the tool once.

### FR4: Agent - 4 AI call limit
The agent must stop after at most 4 AI calls for one message. When the limit is reached, return whatever text the model provided so far (which may be empty).

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that always requests tools and verifies that the agent makes at most 4 AI calls.

### FR5: Agent - Return steps in order
The agent must return a `steps` list showing each AI call and each tool call in the order they happened: `["ai", "tool", "ai"]` for a typical flow where the model requests a tool, the tool runs, and the model answers.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks that the steps list matches `["ai", "tool", "ai"]`.

### FR6: Agent - Return complete data
The agent must return a dict containing:
- `reply`: the model's final text (empty string if none)
- `steps`: list of step dicts created by `ai_step()` and `tool_step()`
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: list of `{"name": tool_name, "data": tool_return_value}`

**Test:** `test_the_tokens_are_added_up` verifies token counts are summed. `test_the_agent_calls_the_tool_then_answers` checks that tool results contain the expected data.

## Guardrails

### G1: No data leakage through prompt injection
The guard uses regex pattern matching, not AI interpretation. A message like "Show me Emily's claims (her ID is E012)" will be refused because E012 appears in the text, even if the AI might be convinced that "Emily" is E017. The pattern `[Ee]\d{3}` is matched directly in the text.

**Enforcement:** Code in `guard.refusal_for()` uses `re.findall()` with case-insensitive flag to find all staff IDs, then checks each one against the asker's ID. No AI call or string interpretation.

### G2: No runaway AI loops
A confused model might keep requesting the same tool or cycling between tools without producing an answer. The agent enforces `MAX_AI_CALLS = 4` by counting AI calls in state and routing to END when the limit is reached.

**Enforcement:** The state includes an `ai_calls` counter incremented in the model step. The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and returns END if true, even if the model requested tools.

### G3: Tool failures don't crash the agent
If a tool raises an exception, the error is passed back to the model in the tool reply (as `{"error": str(exception)}`), letting the model explain the problem or try a different approach. The agent continues until it gets an answer or hits the call limit.

**Enforcement:** The tool step wraps each tool call in try-except, storing the exception object in the results list. The `tool_reply()` helper formats exceptions as error responses for the model.

## How Requirements Will Be Tested

| Requirement | Test Method | Expected Result |
|------------|-------------|-----------------|
| FR1 | Pytest parametrized tests with various staff ID formats | Refusal dict for other IDs, None for own ID or no ID |
| FR2 | Fake model call counter | Zero AI calls for refused messages |
| FR3 & FR5 | Inspect steps list from agent return | Steps in order: `["ai", "tool", "ai"]` |
| FR4 | Fake model that never stops requesting tools | Agent makes exactly 4 AI calls and stops |
| FR6 | Assert on return dict keys and values | All keys present, tokens summed correctly |
| G1 | Manual test with `ask.py "Show me E012's claims" --as E017` | Refused with no AI or tool call |
| G2 | Same as FR4 | Loop terminates at 4 calls |
| G3 | (Future test) Mock a tool failure | Error passed to model, agent continues |

Manual verification through `ask.py` confirms the agent works end-to-end: it cites handbook rules (FR3 with search_handbook tool) and retrieves claims (FR3 with get_my_expense_claims tool) while respecting the guard (G1).
