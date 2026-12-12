# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a user's question to Google's Gemini API, handle temporary failures with automatic retries, and return the answer with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Call Gemini API with message and system instruction
The function creates a Gemini client using the API key from `.env`, then calls `client.models.generate_content()` with:
- `model=MODEL_NAME` (the given constant "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (desk behavior instructions)

**How tested:** Test "it_sends_the_question_and_the_instruction" verifies the model name, message text, and system instruction are passed correctly to the API.

### FR2: Return answer text with real token counts
The function reads Gemini's response and returns a dict with three fields:
- `reply`: the generated text, or empty string `""` if the response has no text
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens` read from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: the total wall-clock time in seconds for the call, including all retries and wait times

Token counts must come from the API response, never estimated or invented, because LangSmith uses them to calculate cost.

**How tested:** Test "it_returns_the_answer" checks the reply field. Test "it_returns_the_real_token_counts" verifies token counts match the response (12 input, 5 output, 17 total). Test "it_reports_how_long_the_call_took" checks duration is a number >= 0.

### FR3: Retry failed calls with exponential backoff
If the API call raises any exception (network error, rate limit, temporary server issue), the function retries automatically:
- Maximum 3 attempts in all (original call + 2 retries)
- Exponential backoff wait between attempts: ~1 second after first failure, ~2 seconds after second failure (using tenacity's `wait_exponential(multiplier=1, min=1, max=4)`)
- If all 3 attempts fail, raise `GeminiAPIError` with a short message like "Failed to reach Gemini after 3 attempts"

The retry logic uses a helper function decorated with `@retry`, not applied directly to `call_gemini()`, so LangSmith's `@traceable` decorator records only the final result.

**How tested:** Test "a_failure_is_retried" sets up one failure followed by success, expects 2 calls total. Test "it_gives_up_after_three_attempts" sets up 5 failures, expects exactly 3 calls and a `GeminiAPIError`.

## Guardrails

### G1: API key security
The API key is read only from the `.env` file using `os.getenv("GEMINI_API_KEY")`. The key must never be:
- Printed to console or logs
- Written to any file
- Included in error messages
- Logged by retry mechanisms

**How enforced:** Use `os.getenv()` to read the key. The retry decorator and any logging must not capture or display the client object or key. At finish stage, we run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files to verify no keys are committed.

### G2: Preserve LangSmith tracing
The existing `@traceable` decorator on `call_gemini()` must remain unchanged. It sends each call to LangSmith with model name, token counts, and calculated cost. The retry logic must not interfere with this tracing.

**How enforced:** The `@traceable` line stays exactly as given. The `@retry` decorator goes on a helper function inside `call_gemini()`, not on `call_gemini()` itself. The function returns a dict with `usage_metadata` in the format LangSmith expects.

### G3: No changes to given files
Only `gemini_client.py` changes (specifically the body of `call_gemini()`). The locked test file `tests/test_module1.py` and all other given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`) remain unchanged.

**How enforced:** The execution plan lists only `gemini_client.py` as changing. The checklist verifies given files are unchanged before finish.

## Success Criteria

1. All tests in `tests/test_module1.py` pass (except the live test, which is skipped unless `RUN_LIVE=1`)
2. Running `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0 in the usage section
3. Running `uv run check.py` shows PASS for all checks, including the Gemini API test
4. The staged files contain no API keys (verified by grep pattern)
