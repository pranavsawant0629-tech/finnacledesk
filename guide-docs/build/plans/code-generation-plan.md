# Code Generation Plan - Module 1: The Gemini Call

## Implementation Steps

### Step 1: Create retry-enabled helper function
- [x] Define `_make_gemini_call(message_text: str, system_instruction: str)` inside `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside the helper: create `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why a helper:** The `@traceable` decorator is already on `call_gemini()`, and we need LangSmith to record the final result with timing and tokens, not each individual retry attempt. The helper handles retries internally.

### Step 2: Implement main call_gemini() logic
- [x] Record start time: `start_time = time.time()`
- [x] Wrap the helper call in try/except to catch tenacity's retry exhaustion
- [x] On success: extract response text, token counts, calculate duration
- [x] On failure (all retries exhausted): raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`

### Step 3: Extract and format response data
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Read token counts from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Map to our format: `{"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}`
- [x] Calculate duration: `duration = time.time() - start_time`

### Step 4: Return formatted result
- [x] Return dict with three keys: `reply`, `usage_metadata`, `duration`
- [x] Ensure the format matches what tests expect and what LangSmith's `@traceable` decorator will read

**Why this structure:** The function measures total wall-clock time (including retries), the helper handles API communication with automatic retries, and we format the response to match both our tests and LangSmith's tracing requirements.

## Technical Details

**Tenacity parameters explained:**
- `stop_after_attempt(3)`: Try the original call plus 2 retries = 3 total attempts
- `wait_exponential(multiplier=1, min=1, max=4)`: Wait between attempts grows exponentially: ~1s after first failure, ~2s after second failure

**Token mapping:**
- Gemini's `usage_metadata.prompt_token_count` → our `input_tokens`
- Gemini's `usage_metadata.candidates_token_count` → our `output_tokens`  
- Gemini's `usage_metadata.total_token_count` → our `total_tokens`

**Error handling:**
- Any exception during the API call triggers a retry
- After 3 failed attempts, tenacity raises `tenacity.RetryError`
- We catch that and raise `GeminiAPIError` with a short message
- `handler.py` then converts it to a friendly user message

## Estimated Code Size
Approximately 35-40 lines of implementation code inside `call_gemini()`.
