# Requirements Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
The guard needs to identify staff IDs like E012 or e012 in the message text. Should the guard:

A. Match only the exact patterns `E\d\d\d` or `e\d\d\d` (three digits after E)?  
B. Match any pattern like `E` followed by one or more digits (E1, E12, E012, E0123)?  
C. Match only when the staff ID appears as a standalone word (not part of a larger word)?  
D. Other (please describe)

**Recommended:** A - The given examples show exactly three digits (E012, e012), and the employee data likely uses this consistent format.

[Answer]:

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs, for example "Compare E012's and E015's claims", should the guard:

A. Refuse if ANY mentioned ID is not the asker's?  
B. Refuse only if ALL mentioned IDs are not the asker's?  
C. Allow messages that include the asker's own ID even if others are mentioned?  
D. Other (please describe)

**Recommended:** A - The requirement says "names a staff ID other than the asker's", so if any other ID appears, refuse it. This is the safest interpretation for security.

[Answer]:

---

## Question 3: Agent loop termination
The agent must stop after 4 AI calls. When this limit is reached, should the agent:

A. Return whatever text the model provided so far (might be empty)?  
B. Return a specific message like "I need more steps to answer this"?  
C. Count only completed AI calls, not ones that failed?  
D. Other (please describe)

**Recommended:** A - The test checks that `ai_calls <= 4` and accepts an empty reply when the limit is hit. The requirement says "stops after 4 AI calls", not "answers after 4 AI calls".

[Answer]:

---

## Question 4: Tool call failures
If a tool call fails (raises an exception), should the agent:

A. Pass the error back to the model so it can respond or try a different tool?  
B. Stop immediately and return an error message?  
C. Skip that tool and continue the loop?  
D. Other (please describe)

**Recommended:** A - The given `tool_reply()` function handles errors by putting them in a `{"error": str(result)}` response, which suggests the model should see them. This lets the model explain the problem or try another approach.

[Answer]:

---

## Question 5: Conversation structure
The agent starts with the user's message. After each AI call that requests tools, should the conversation:

A. Contain: user message, then model reply (with tool calls), then tool results, then model reply, etc.?  
B. Keep the entire history in the conversation for each AI call?  
C. Reset the conversation for each AI call (only user message + latest tool results)?  
D. Other (please describe)

**Recommended:** A and B together - Gemini (and most models) need the full conversation history: the user's question, each model reply (including its tool requests), and each tool result. This is how `call_model()` returns the model's Content object "to keep in the conversation".

[Answer]:

---

## Question 6: Steps ordering
The requirement says "steps in the order they happened". For a typical flow (AI call → tool call → AI call → answer), should this be:

A. `["ai", "tool", "ai"]` - each AI step immediately followed by its tool steps, then the next AI step?  
B. `["ai", "ai", "tool"]` - all AI steps first, then all tool steps?  
C. `["tool", "ai", "tool", "ai"]` - tool steps before the AI steps that requested them?  
D. Other (please describe)

**Recommended:** A - The test expects `["ai", "tool", "ai"]`. First the model is called (ai), it requests a tool, the tool runs (tool), the results go back to the model (ai), and it answers.

[Answer]:

---

## Assumptions

1. **LangGraph state structure**: I'll use a TypedDict or dict for state with keys: `conversation` (list of Content objects), `steps` (list of step dicts), `ai_calls` (int), `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` (list), and `reply` (str).

2. **Edge routing logic**: The routing edge will check two conditions: (1) did the last AI call request tools? (2) have we made fewer than MAX_AI_CALLS calls? If both true, go to tool step; otherwise end.

3. **Case sensitivity**: The guard will match staff IDs case-insensitively (E012 or e012) since the requirement explicitly mentions both.

4. **Guard refusal format**: The refusal dict has two keys: `title` (short heading) and `reason` (explanation). Both should be in plain language suitable for showing to an employee.

5. **No streaming**: The agent returns a complete answer, not a stream. This matches the test expectations and the handler's structure.

6. **Tools list**: The agent will get the tools list once at the start using `list_tools(session)` and use the same list for all AI calls in this message.
