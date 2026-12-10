# Execution Plan: Module 3b - Guard and Agent

## Files to Change (in order)

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)` function.

**How:** Use a regex to find all staff IDs in the format E followed by 3 digits (case-insensitive). Compare each found ID against the asker's ID. If any ID is different, return a refusal dict. Otherwise return None.

**Why first:** The guard is simpler than the agent (no async, no LangGraph), so it's a good warm-up. Also, it's tested independently of the agent.

---

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)` function.

**How:** 
- Import LangGraph classes (`StateGraph`, `END`) and types from `google.genai` and `model_tools`
- Define the state structure (a TypedDict or dict with conversation, counters, lists, session, asker_id)
- Write `model_step(state)`: calls `call_model()`, updates conversation and counters, appends ai_step, returns state
- Write `tool_step(state)`: calls `call_tool()` for each requested tool, appends tool_step and tool results, appends tool_reply to conversation, returns state
- Write `route_after_model(state)`: returns "tool_step" if tools requested and under 4 calls, else END
- Build the graph: add nodes, add edges (START → model, model → conditional, tool → model), compile
- Initialize state with the user's message, invoke the graph
- Extract and return the result dict

**Why second:** The agent depends on understanding the guard's pattern (both are guardrails), and it's the more complex piece. Building it after the guard lets us test incrementally.

---

## Tests to Run

### During development:
- `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` - check guard refuses
- `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own` - check guard allows
- `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` - check basic agent flow
- `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` - check limit

### Final verification:
- `uv run pytest tests/test_module3b.py` - all tests
- `uv run ask.py "What is my meal limit?" --as E012` - real handbook search
- `uv run ask.py "What is the status of my last claim?" --as E017` - real claims tool
- `uv run ask.py "Show me E012's claims" --as E017` - real refusal
- `uv run check.py` - linters and type checks

---

## What We Will NOT Do

**Conversation memory:** Each message is independent. The agent doesn't remember earlier messages in the conversation. (The full build has multi-turn memory.)

**Follow-up questions:** If the agent needs more information, it doesn't ask the employee. It works with what it has or tells them to contact Finance. (The full build can ask clarifying questions.)

**Allow-list for policy questions:** The guard refuses all mentions of other employee IDs, even for policy questions like "What are E012's meal limits?" that don't access personal data. (The full build has a YAML allow-list for safe patterns.)

**Adaptive limits:** The 4-call limit is fixed. It doesn't adjust based on tool complexity or question type. (The full build might allow more calls for complex multi-step questions.)

**Retry logic:** If a tool fails, the agent passes the error to the model but doesn't automatically retry with different parameters. (The full build might have smarter retry strategies.)

**Streaming:** The agent waits for each complete response. It doesn't stream tokens to the user as they're generated. (The full build might stream for better UX.)

---

## Implementation Notes

- The regex for staff IDs will be: `r'\bE\d{3}\b'` with `re.IGNORECASE` flag. The `\b` word boundary prevents matching inside larger strings like "BE012FORE".

- LangGraph's state passing: each node function receives state and returns the modified state. The framework merges the returned dict into state automatically.

- The routing function returns a string (the node name) or `END` (from langgraph.graph). It must not modify state.

- Error handling in tool_step: wrap each `call_tool()` in try/except, store Exception objects in the results list, and pass them to `tool_reply()` which already handles them.

- The conversation list grows: user message, model reply, tool results, model reply, tool results, model reply... Each model Content and each tool_reply Content gets appended.

- Token counting: sum `usage_metadata["input_tokens"]` etc. from each `call_model()` result into the state's counters.

- The final return pulls fields from the final state: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.
