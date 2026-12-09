# Execution Plan - Module 1: The Gemini Call

## What Will Change

### File: `gemini_client.py`
**Change:** Fill the body of the `call_gemini(message_text, system_instruction)` function.

**Current state:** The function raises `NotImplementedError("Module 1: fill in call_gemini()")`.

**After this module:** The function will:
1. Create a Gemini client with the API key from the environment
2. Call `generate_content()` with the model, message, and system instruction
3. Extract the reply text, token counts, and measure duration
4. Return a dict with `reply`, `usage_metadata`, and `duration`
5. Retry up to 3 times total on failures, with exponential backoff (1s, 2s waits)
6. Raise `GeminiAPIError` if all 3 attempts fail

**Why this file:** This is the only file with incomplete code. All other files are given and working.

---

## Implementation Order

### Step 1: Write the `call_gemini()` function body
- Record start time
- Create the retry wrapper using tenacity's `@retry` decorator (applied inside the function via a helper, or by wrapping the actual call logic)
- Inside the retry logic:
  - Create Gemini client with API key
  - Call `generate_content()` with correct parameters
  - Extract reply text (safely, defaulting to "")
  - Extract token counts from `usage_metadata`
- Record end time and calculate duration
- Return the dict with all required fields
- Handle the final failure case by raising `GeminiAPIError`

**Why first:** This is the only task. Everything else is already implemented.

---

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module1.py` already has complete coverage:
- Sending correct parameters to Gemini
- Returning the reply text
- Returning real token counts (not made up)
- Reporting duration
- Retrying on failure
- Giving up after 3 attempts

If I want to add extra validation (for example, testing a specific edge case), I could create `tests/test_module1_extra.py`, but the existing tests are sufficient to prove the requirements.

---

## What Will NOT Be Done

**Not changing these files:**
- `handler.py` - Already calls `call_gemini()` correctly
- `main.py` - The FastAPI server is complete
- `ask.py` - The CLI tool works as-is
- `check.py` - The validation script is ready
- `ui/` folder - The chat page UI is given
- `tests/test_module1.py` - Locked test file, cannot be changed
- `pyproject.toml` - Library versions stay as-is
- `.env` - Keys are already set up (checked by `check.py`)

**Not adding logging:** The existing `@traceable` decorator already sends data to LangSmith. No extra logging needed.

**Not handling image inputs:** Module 1 is text-only. `handler.py` already rejects images before calling `call_gemini()`.

**Not implementing conversation history:** Module 1 passes single messages only. History handling comes in a later module.

---

## Verification Steps

After writing the code:

1. **Run unit tests:** `uv run pytest tests/test_module1.py`
   - Expected: All tests pass except `test_live_gemini_answers` (marked `@pytest.mark.live`, skipped by default)

2. **Test via CLI:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Expected: JSON output with a reply and `usage` showing real token counts > 0

3. **Run full validation:** `uv run check.py`
   - Expected: All 7 checks PASS

4. **Test via chat endpoint:** Use TestClient to POST to `/api/chat`
   - Expected: Response with reply, steps, and usage (this is part of `check.py`)
