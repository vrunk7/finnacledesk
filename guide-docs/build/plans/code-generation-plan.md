# Code Generation Plan - Module 1: The Gemini Call

## File: `gemini_client.py`

### Step 1: Create inner function with retry decorator
- [x] Define an inner function `_call_with_retry()` that will contain the actual Gemini API call logic
- [x] Apply tenacity's `@retry` decorator to this inner function with:
  - `stop=stop_after_attempt(3)` - maximum 3 attempts total
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - wait 1s before 2nd attempt, 2s before 3rd
  - `reraise=True` - let the last exception bubble up so we can catch it

**Why an inner function:** The `@traceable` decorator is already on `call_gemini()`. Putting `@retry` on an inner function keeps the decorators separate and clean, and lets us measure total duration (including retries) in the outer function.

---

### Step 2: Implement the retry logic
- [x] Inside `_call_with_retry()`:
  - Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Create config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
  - Call API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
  - Return the response object

**Why this structure:** This matches the exact call signature from the rules, and isolates the retryable part (the API call itself).

---

### Step 3: Measure duration and call the retry function
- [x] In the outer `call_gemini()` function:
  - Record start time: `start_time = time.time()`
  - Wrap the retry call in try/except to catch final failures
  - Call `response = _call_with_retry()`
  - Record end time and calculate duration: `duration = time.time() - start_time`

**Why here:** Measuring at the outer function level captures the total time including all retry waits, which is what FR4 requires.

---

### Step 4: Extract reply text safely
- [x] Get the reply text: `reply = getattr(response, 'text', '') or ""`
- [x] This handles both missing `.text` attribute and None values

**Why this approach:** The `getattr()` with default handles missing attributes, and `or ""` catches None. This matches answer B from the questions: safe extraction with empty string fallback.

---

### Step 5: Extract token counts
- [x] Access `response.usage_metadata`
- [x] Read three values:
  - `prompt_token_count` → `input_tokens`
  - `candidates_token_count` → `output_tokens`
  - `total_token_count` → `total_tokens`
- [x] Build the usage dict: `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`

**Why these mappings:** The student's answer to question 6 specified this exact mapping. LangSmith's `@traceable` decorator looks for `usage_metadata` in the return dict to track token costs.

---

### Step 6: Return success result
- [x] Return a dict with three keys:
  - `"reply"`: the extracted text
  - `"usage_metadata"`: the token counts dict
  - `"duration"`: the duration in seconds

**Why this structure:** This matches what `handler.py` expects (it accesses `result["reply"]`, `result["duration"]`, and `result["usage_metadata"]`).

---

### Step 7: Handle final failure
- [x] In the except block, catch any exception from `_call_with_retry()`
- [x] Raise `GeminiAPIError(f"Failed after 3 attempts: {str(e)}")`

**Why this message:** Matches answer C from question 4 - shows attempt count and the last error message for debugging.

---

## Verification After Each Step

As I write the code, I'll verify:
- **After steps 1-7:** Code compiles (no syntax errors)
- **After all steps:** Run `uv run pytest tests/test_module1.py` to verify all tests pass

## Final Structure

```python
@traceable(...)  # existing decorator stays
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""  # existing docstring stays
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)
    def _call_with_retry():
        # Step 2: Create client and call API
        ...
    
    start_time = time.time()  # Step 3
    
    try:
        response = _call_with_retry()  # Step 3
        duration = time.time() - start_time  # Step 3
        
        reply = getattr(response, 'text', '') or ""  # Step 4
        
        # Step 5: Extract tokens
        usage_metadata = {
            "input_tokens": response.usage_metadata.prompt_token_count,
            "output_tokens": response.usage_metadata.candidates_token_count,
            "total_tokens": response.usage_metadata.total_token_count,
        }
        
        # Step 6: Return success
        return {
            "reply": reply,
            "usage_metadata": usage_metadata,
            "duration": duration
        }
    except Exception as e:
        # Step 7: Handle failure
        raise GeminiAPIError(f"Failed after 3 attempts: {str(e)}")
```
