# Code Generation Plan: Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module at the top of `guard.py`
- [x] Write regex pattern to match staff IDs: `[Ee]\d{3}`
- [x] Use `re.findall()` to extract all staff IDs from the text
- [x] Compare each found ID to `asker_id` (case-insensitive)
- [x] If any ID doesn't match, return dict with `title` and `reason`
- [x] If all IDs match the asker (or no IDs found), return `None`
- [x] Add a docstring explaining the function's behavior

## Step 2: Set up agent.py imports and constants
- [x] Import `StateGraph`, `END` from `langgraph.graph`
- [x] Import `TypedDict` from `typing` for state type hints
- [x] Import all helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Import `types` from `google.genai` for Content objects
- [x] Import `time` for timing tool calls
- [x] Keep the existing `MAX_AI_CALLS = 4` constant

## Step 3: Define the state structure
- [x] Create a `TypedDict` named `AgentState` with fields:
  - `conversation`: list (of Content objects)
  - `steps`: list (of step dicts)
  - `ai_calls`: int
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int
  - `tool_results`: list (of tool result dicts)
  - `reply`: str
  - `session`: ClientSession
  - `asker_id`: str
  - `tools`: list (of tool dicts)

## Step 4: Implement model_step(state)
- [x] Add async function signature: `async def model_step(state: AgentState) -> AgentState:`
- [x] Extract conversation and tools from state
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Store the result
- [x] Append the model's Content to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add result's input_tokens, output_tokens, total_tokens to state's accumulators
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Store `result["tool_calls"]` in state for the routing function (use a new key `last_tool_calls`)
- [x] Return the updated state

## Step 5: Implement tool_step(state)
- [x] Add async function signature: `async def tool_step(state: AgentState) -> AgentState:`
- [x] Extract the last model response's tool calls from state (the `last_tool_calls` we stored)
- [x] Create empty list `calls_and_results` for tool_reply()
- [x] For each tool call:
  - [x] Record start time with `time.time()`
  - [x] Try to call the tool with `await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])`
  - [x] On success, store the result
  - [x] On exception, store the exception object
  - [x] Calculate elapsed time
  - [x] Append `tool_step(call.name, result_or_error, seconds)` to `state["steps"]`
  - [x] Append `{"name": call.name, "data": result_or_error}` to `state["tool_results"]`
  - [x] Append `(call, result_or_error)` to `calls_and_results`
- [x] Create tool reply message with `tool_reply(calls_and_results)`
- [x] Append the tool reply Content to `state["conversation"]`
- [x] Return the updated state

## Step 6: Implement should_continue(state)
- [x] Add function signature: `def should_continue(state: AgentState) -> str:`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: return `END`
- [x] Check if `state.get("last_tool_calls")` exists and is not empty: return `"tools"`
- [x] Otherwise return `END`

## Step 7: Build the LangGraph StateGraph
- [x] In a helper function (or at module level), create the graph:
  - [x] `graph = StateGraph(AgentState)`
  - [x] `graph.add_node("model", model_step)`
  - [x] `graph.add_node("tools", tool_step)`
  - [x] `graph.set_entry_point("model")`
  - [x] `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
  - [x] `graph.add_edge("tools", "model")`
  - [x] `compiled = graph.compile()`
  - [x] Return `compiled`

## Step 8: Implement answer(session, text, asker_id)
- [x] Add async function signature matching the existing stub
- [x] Get tools list: `tools = await list_tools(session)`
- [x] Create initial user message: `types.Content(role="user", parts=[types.Part(text=text)])`
- [x] Initialize state dict with:
  - [x] `conversation`: list with the user message
  - [x] `steps`: empty list
  - [x] `ai_calls`: 0
  - [x] `input_tokens`, `output_tokens`, `total_tokens`: 0
  - [x] `tool_results`: empty list
  - [x] `reply`: empty string
  - [x] `session`: the session parameter
  - [x] `asker_id`: the asker_id parameter
  - [x] `tools`: the tools list
  - [x] `last_tool_calls`: empty list
- [x] Get the compiled graph (call the helper from step 7)
- [x] Run the graph: `final_state = await compiled.ainvoke(state)`
- [x] Extract and return dict with keys: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`
- [x] Return the dict

## Step 9: Verify and clean up
- [x] Remove the old NotImplementedError lines
- [x] Ensure all functions have proper docstrings
- [x] Check that imports are organized (standard library, third-party, local)
- [x] Verify that `guard.py` has no unused imports
- [x] Verify that `agent.py` follows the existing code style
