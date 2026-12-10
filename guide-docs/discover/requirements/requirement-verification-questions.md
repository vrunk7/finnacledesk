# Requirement Verification Questions: Module 3b

## Questions

### Q1: Staff ID pattern matching
When checking for staff IDs in the message text, should the guard match only the exact format "E" followed by 3 digits (like E012, e012), or should it also catch variations like "E12" (without leading zero) or "employee 012"?

**Options:**
A. Match only E followed by exactly 3 digits (E012, e012)  
B. Match E followed by 2 or 3 digits (E12, E012, e12, e012)  
C. Also match patterns like "employee 012" or "staff 012"  
D. Other (please describe)

**Recommended:** A - The test file and CSV data show staff IDs are always E plus 3 digits, and test cases use E012/e012 format only.

[Answer]: A

---

### Q2: Multiple staff IDs in one message
If a message contains multiple staff IDs (e.g., "Compare E012's claims with E013's claims"), what should the guard do?

**Options:**
A. Refuse if any staff ID other than the asker's is mentioned  
B. Refuse only if all mentioned staff IDs are different from the asker's  
C. Count how many IDs differ and refuse based on a threshold  
D. Other (please describe)

**Recommended:** A - The requirement says "names a staff ID other than the asker's" (singular focus on protecting any other employee's data).

[Answer]: A

---

### Q3: LangGraph state structure
What fields should the state dictionary contain for the agent?

**Options:**
A. Only: conversation (list of Contents), ai_calls (int), steps (list), tool_results (list), reply (str)  
B. Also include: input_tokens, output_tokens, total_tokens as separate counters  
C. Also include: session and asker_id for use in steps  
D. Other (please describe)

**Recommended:** C - The agent needs to track the conversation, counts, and results, plus pass session and asker_id to call tools correctly.

[Answer]: C

---

### Q4: Edge routing logic after MAX_AI_CALLS
When the agent reaches 4 AI calls, should the edge:

**Options:**
A. End immediately without checking if the model provided an answer  
B. Check if the model provided text in the last call; if yes, end, if no ask one more time  
C. End and return whatever reply exists (even if empty)  
D. Other (please describe)

**Recommended:** C - The test `test_the_agent_stops_after_four_ai_calls` expects the loop to stop at 4 AI calls regardless, and the reply is "" if the model gave none.

[Answer]: C

---

### Q5: Tool error handling
If a tool call fails (raises an exception), should the agent:

**Options:**
A. Pass the error back to the model in the tool_reply and let it try again  
B. Stop immediately and return an error response  
C. Skip the failed tool and continue with other requested tools  
D. Other (please describe)

**Recommended:** A - The given `tool_reply()` accepts Exception objects, suggesting errors should go back to the model for it to handle or explain.

[Answer]: C

---

### Q6: Empty tool calls list
After the model step, if the model returns no tool calls and no text (empty response), should the edge:

**Options:**
A. End the conversation (treat as final answer)  
B. Loop back to the model to try again  
C. Return a default error message  
D. Other (please describe)

**Recommended:** A - If the model gives neither tools nor text, it's done (possibly confused, but we end rather than loop).

[Answer]: A

---

## Assumptions

1. **Staff ID format:** Staff IDs in messages will follow the pattern shown in `employees.csv`: the letter E (case-insensitive) followed by exactly 3 digits.

2. **Guard runs first:** The guard check happens before any MCP session is opened, so we don't need to worry about session management in `guard.py`.

3. **LangGraph basics:** We'll use `StateGraph` with `add_node()` for the two steps and `add_conditional_edges()` for routing. State is a TypedDict or regular dict. The graph is compiled and invoked with `.invoke()`.

4. **Model first:** The agent starts with a model call (the employee's question is the first user message), not with a tool call.

5. **Tool results accumulate:** Each tool call's result is appended to the `tool_results` list in state, so the agent can return all tool calls that happened.

6. **Steps ordering:** Steps are appended in chronological order as the agent progresses: each `ai_step()` when the model is called, each `tool_step()` when a tool runs.

7. **Tokens sum across calls:** The agent sums `input_tokens`, `output_tokens`, and `total_tokens` across all AI calls to report total usage.

8. **No streaming:** The agent makes discrete calls and waits for each response; there's no streaming or partial results.

9. **Session lifecycle:** The MCP session is already open when `agent.answer()` is called, and it closes automatically after the function returns (handled by `run_with_mcp()`).

10. **Refusal format:** The guard returns `{"title": str, "reason": str}` or `None`. The title and reason should be user-friendly plain language.
