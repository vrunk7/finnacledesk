# Requirements Verification Questions - Module 1

## Question 1: Error types to retry
Which errors should trigger a retry attempt?

A. Only HTTP 503 (service overloaded) errors  
B. Any RuntimeError or similar exception from Gemini  
C. All exceptions except authentication/API key errors  
D. Other (please describe)

**Recommended: C** - Retry on any error except authentication failures, since network issues, rate limits, and temporary server problems can all be transient. Authentication errors mean the key is wrong and won't succeed on retry.

[Answer]: C, Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them

---

## Question 2: What to do with an empty response
If Gemini returns successfully but with no text in the response, what should happen?

A. Return empty string "" in the reply field  
B. Raise GeminiAPIError("Empty response from Gemini")  
C. Retry the call (counts as a failed attempt)  
D. Other (please describe)

**Recommended: A** - Return the empty string. The handler can deal with it, and it's a valid response (Gemini chose not to answer). An empty response isn't a failure that needs retry.

[Answer]: A

---

## Question 3: Timing what goes into duration
What should the `duration` field measure?

A. Only the time for the successful API call  
B. Total time including all retry attempts and waits  
C. Only the network time (exclude retry waits)  
D. Other (please describe)

**Recommended: B** - Total time including retries and waits. This tells the user how long their request actually took end-to-end, which is what matters for user experience.

[Answer]: B

---

## Question 4: GeminiAPIError message content
When all 3 attempts fail, what should the GeminiAPIError message say?

A. Generic: "Gemini API unavailable after 3 attempts"  
B. Include the last error's message: "Gemini API failed: {last_error}"  
C. Count and last error: "Failed after 3 attempts: {last_error}"  
D. Other (please describe)

**Recommended: C** - Shows both that we tried multiple times and what went wrong. Helps with debugging while keeping it short.

[Answer]: C

---

## Question 5: Extracting the reply text
How should we get the text from Gemini's response?

A. Use `response.text` directly  
B. Check if `response.text` exists first, default to ""  
C. Access `response.candidates[0].content.parts[0].text`  
D. Other (please describe)

**Recommended: B** - The response object has a `.text` convenience property according to the Google genai SDK docs. Check it exists and default to empty string if not, to handle edge cases gracefully.

[Answer]: B

## 6. Which names do the token counts use? 
[Answer]: Map them: prompt_token_count to input_tokens, candidates_token_count to output_tokens, total_token_count to total_tokens, read from usage_metadata.

## 7. What if usage_metadata is missing from the response? 
[Answers]: Don't handle it specially. Read the token counts from usage_metadata, mapped as in the answer about token names.

## 8. Should each retry be logged?
[Answer]: No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings.

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **The `@traceable` decorator doesn't interfere with the retry logic** - tenacity's `@retry` decorator will work alongside it (decorator order: `@traceable` first, then the function).

2. **Environment variable is always present** - The `.env` file has `GEMINI_API_KEY` set, so `os.getenv("GEMINI_API_KEY")` won't return None. The check.py validates this before calling our function.

3. **Model name is correct** - `MODEL_NAME = "gemini-3.5-flash-lite"` in the existing code is the right model identifier for the Google genai SDK.

4. **Token counts are always present in successful responses** - When Gemini returns successfully, `usage_metadata` will have `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields.

5. **The function is called with valid inputs** - `message_text` and `system_instruction` are always strings (handler.py ensures this).

Do any of these assumptions need correction?
