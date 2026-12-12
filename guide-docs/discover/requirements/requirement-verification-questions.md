# Requirements Verification Questions - Module 1

## Question 1: Response text handling
When Gemini returns a response, what should we do if the response has no text (empty or None)?

A. Return an empty string `""` for the reply field  
B. Raise GeminiAPIError  
C. Retry the call  
D. Other (please describe)

**Recommended:** A - Return an empty string `""`  
**Reason:** The docstring says `reply: the answer's text ("" if there is none)`, so empty responses should be valid, not errors.

[Answer]: "Return the empty string as it is."


## Question 2: Exception types to retry
Which exceptions should trigger a retry attempt?

A. All exceptions (RuntimeError, ValueError, network errors, etc.)  
B. Only specific Gemini API errors (like 503 overload)  
C. Only exceptions with "503" or "overload" in the message  
D. Other (please describe)

**Recommended:** A - All exceptions  
**Reason:** The test uses a plain `RuntimeError` and expects it to retry. Network issues, rate limits, and temporary failures all deserve a retry. We'll attempt 3 times regardless of the error type.

[Answer]:"Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them."


## Question 3: Duration measurement with retries
The function returns `duration` in seconds. Should this include the time spent on failed attempts?

A. Yes, include all retry attempts and wait times  
B. No, only the final successful call  
C. Other (please describe)

**Recommended:** A - Yes, include all retry attempts and wait times  
**Reason:** The docstring says "the seconds the call took, including any retries." This gives users the real wall-clock time, which matters for performance monitoring.

[Answer]:"Yes: the total time, including the retries and waits, as the docstring says."


## Question 4: Error message after 3 failures
When all 3 attempts fail, what message should GeminiAPIError contain?

A. The original exception message from the last attempt  
B. A generic message like "Gemini API failed after 3 attempts"  
C. A detailed message listing all failures  
D. Other (please describe)

**Recommended:** B - A generic message like "Gemini API failed after 3 attempts"  
**Reason:** The rules say "raise GeminiAPIError with a short message." The handler already shows a friendly message to users, so we just need something brief for logging.

[Answer]:"A short message such as 'Failed to reach Gemini after 3 attempts'; handler.py turns it into the friendly reply. Nothing logs the key or the settings."


## Question 5: Tenacity decorator vs manual retry
Should we use tenacity's `@retry` decorator or implement retry logic manually?

A. Use `@retry` decorator on a helper function  
B. Use `@retry` decorator directly on `call_gemini()`  
C. Implement retry manually with a loop  
D. Other (please describe)

**Recommended:** A - Use `@retry` decorator on a helper function  
**Reason:** The `@traceable` decorator is already on `call_gemini()`, and we want LangSmith to record the final result, not each retry. We'll create a helper function with `@retry` that makes the actual API call, then `call_gemini()` times it and formats the response.

[Answer]:" Use `@retry` decorator on a helper function"


## Assumptions

1. **API client creation:** We'll create a new `genai.Client` instance for each call rather than reusing one, since the function signature doesn't accept a client parameter.

2. **Token count field names:** Based on the test file, Gemini's response has `usage_metadata` with fields `prompt_token_count`, `candidates_token_count`, and `total_token_count`. We'll map these to `input_tokens`, `output_tokens`, and `total_tokens` in our return dict.

3. **Response text access:** Gemini's response object has a `.text` attribute that contains the generated text, as shown in the FakeClient test fixture.

4. **Wait times:** We'll use tenacity's `wait_exponential(multiplier=1, min=1, max=4)` as specified in the rules, which gives wait times of approximately 1s, 2s, 4s between attempts.

5. **No logging of API key:** The retry logic should not log the API key or the full client object. We'll only log high-level retry events if needed.
