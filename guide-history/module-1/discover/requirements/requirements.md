# Requirements - Module 1: The Gemini Call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send questions to Google's Gemini AI and get back answers with accurate token counts. The function must handle temporary failures by retrying, and must report how long each request took.

## Functional Requirements

### FR1: Call Gemini with the right parameters
The function creates a Gemini client using the API key from the environment (`GEMINI_API_KEY`), then calls `generate_content()` with:
- The model name (`MODEL_NAME` constant)
- The user's message text as the content
- The system instruction in a `GenerateContentConfig` object

**Why:** This is how the Google genai SDK expects the call to be structured. The system instruction tells Gemini its role (the FinnacleDesk assistant), and the message text is what the employee asked.

**Test:** `test_it_sends_the_question_and_the_instruction` checks that the model name, message text, and system instruction reach the Gemini API.

---

### FR2: Return the reply text safely
Extract the response text using the `.text` property. If it doesn't exist or is None, return an empty string instead.

**Why:** An empty response is valid (Gemini sometimes returns nothing), and the handler knows how to deal with it. Crashing on an empty response would be worse than passing it along.

**Test:** `test_it_returns_the_answer` verifies the reply comes back in the `reply` field. Manual testing with `ask.py` will show the actual text.

---

### FR3: Return real token counts, never estimated
Read three counts from the response's `usage_metadata`:
- `prompt_token_count` → `input_tokens`
- `candidates_token_count` → `output_tokens`
- `total_token_count` → `total_tokens`

Return them in a dict under the `usage_metadata` key.

**Why:** LangSmith uses these numbers to calculate cost. Making them up or estimating would give false cost data. Google charges by these exact token counts.

**Test:** `test_it_returns_the_real_token_counts` checks that the returned dict has `input_tokens`, `output_tokens`, and `total_tokens` matching what the response provided.

---

### FR4: Measure total request duration
Record the time before the first attempt and after the successful (or final failed) attempt. Return the difference in seconds as a float in the `duration` field.

**Why:** The employee needs to know how long their request took, including any retries and waits. This helps the desk track performance and user experience.

**Test:** `test_it_reports_how_long_the_call_took` checks that `duration` is a number >= 0.

---

### FR5: Retry failed calls up to 3 attempts total
If a call fails (any exception except authentication errors), wait and try again. Use exponential backoff: wait 1 second before the second attempt, 2 seconds before the third. Stop after 3 attempts total.

**Why:** Gemini can be temporarily overloaded or have network issues. Retrying with increasing waits gives transient problems time to clear. Three attempts balance reliability with not making the employee wait too long.

**Test:** `test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds. `test_it_gives_up_after_three_attempts` verifies that after 3 failures, the function raises an exception and doesn't try a 4th time.

---

### FR6: Raise GeminiAPIError when all attempts fail
After 3 failed attempts, raise a `GeminiAPIError` with a message like "Failed after 3 attempts: {last_error_message}".

**Why:** The handler catches this specific exception type and shows the employee a friendly message. Including the error helps with debugging.

**Test:** `test_it_gives_up_after_three_attempts` checks that `GeminiAPIError` is raised after 3 attempts.

---

## Guardrails

### G1: Never expose the API key
The key is read from the environment variable only. It must never be printed to stdout/stderr, written to a log file, or included in any exception message.

**How enforced:** The existing code already loads it via `os.getenv()` and doesn't log it. Our new code will not add any logging of the key or the client configuration.

**Test:** At Finish stage, run the key check command on staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`. It must find nothing.

---

### G2: Don't change given code
The imports, `MODEL_NAME`, `GeminiAPIError`, and the `@traceable` decorator in `gemini_client.py` are given. No other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) may be changed.

**How enforced:** Manual review at Code and test run stage. Only the body of `call_gemini()` will be written.

**Test:** Check the git diff before commit. Only `gemini_client.py` should appear (unless an extra test file is added).

---

### G3: Use exact library versions
The versions in `pyproject.toml` are locked. Don't change them based on memory or assumptions.

**How enforced:** No edits to `pyproject.toml`. If a version seems wrong, check PyPI first (not done in this module since all versions are confirmed working).

**Test:** `git diff pyproject.toml` at Finish must show no changes.

---

## Success Criteria

1. **`uv run pytest tests/test_module1.py` passes** (all tests except the live one, which is skipped)
2. **`uv run ask.py "What is FinnacleDesk?" --as E012` prints a JSON response with a reply and usage showing real token counts > 0**
3. **`uv run check.py` passes every line** (all 7 checks PASS)
