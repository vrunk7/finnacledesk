# Code Generation Plan: Module 3b - Guard and Agent

## Part 1: guard.py

- [x] **Step 1.1:** Import `re` module at the top of the file
- [x] **Step 1.2:** Write the regex pattern and logic in `refusal_for()`:
  - Create pattern `r'\bE\d{3}\b'` with `re.IGNORECASE` 
  - Find all matches in `text`
  - Convert asker_id to uppercase for comparison
  - Check if any matched ID (uppercased) differs from asker_id
  - If yes: return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
  - If no: return `None`
- [x] **Step 1.3:** Test guard with: `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
- [x] **Step 1.4:** Test guard with: `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`
- [x] **Step 1.5:** Test guard integration: `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call -v`

## Part 2: agent.py

- [x] **Step 2.1:** Add imports at the top:
  - `from typing import Literal`
  - `from langgraph.graph import StateGraph, END, START`
  - `from google.genai import types`
  - Import helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`

- [x] **Step 2.2:** Define the state TypedDict (or use dict type hints):
  ```python
  class AgentState(TypedDict):
      conversation: list[types.Content]
      ai_calls: int
      steps: list[dict]
      tool_results: list[dict]
      input_tokens: int
      output_tokens: int
      total_tokens: int
      reply: str
      session: ClientSession
      asker_id: str
  ```

- [x] **Step 2.3:** Write `model_step(state: AgentState) -> AgentState` function:
  - Get tools list: `tools = await list_tools(state["session"])`
  - Call model: `result = await call_model(state["conversation"], tools)`
  - Append model's content to conversation: `state["conversation"].append(result["content"])`
  - Increment ai_calls: `state["ai_calls"] += 1`
  - Add tokens: `state["input_tokens"] += result["usage_metadata"]["input_tokens"]` (and output, total)
  - Update reply: `state["reply"] = result["text"]`
  - Append step: `state["steps"].append(ai_step(state["ai_calls"], result))`
  - Store tool_calls in state (for routing): `state["tool_calls"] = result["tool_calls"]`
  - Return `state`

- [x] **Step 2.4:** Write `tool_step(state: AgentState) -> AgentState` function:
  - Import `time` module for timing
  - Get tool_calls from state
  - Create empty list: `calls_and_results = []`
  - For each call in tool_calls:
    - Start timer: `start = time.time()`
    - Try calling tool: `result = await call_tool(state["session"], call.name, call.args, state["asker_id"])`
    - Except Exception as e: `result = e`
    - Calculate seconds: `seconds = round(time.time() - start, 2)`
    - Append tool step: `state["steps"].append(tool_step(call.name, result, seconds))`
    - If not exception, append to tool_results: `state["tool_results"].append({"name": call.name, "data": result})`
    - Add to calls_and_results: `calls_and_results.append((call, result))`
  - Append tool reply to conversation: `state["conversation"].append(tool_reply(calls_and_results))`
  - Remove tool_calls from state (cleanup): `state.pop("tool_calls", None)`
  - Return `state`

- [x] **Step 2.5:** Write `route_after_model(state: AgentState) -> Literal["tool_step", "__end__"]` function:
  - If `state["ai_calls"] >= MAX_AI_CALLS`: return `END`
  - If `state.get("tool_calls")`: return `"tool_step"`
  - Else: return `END`

- [x] **Step 2.6:** Write the main `answer()` function that builds and runs the graph:
  - Get tools list first: `tools = await list_tools(session)`
  - Initialize state dict with:
    - `conversation`: `[types.Content(role="user", parts=[types.Part(text=text)])]`
    - All counters at 0: `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`
    - Empty lists: `steps`, `tool_results`
    - Empty string: `reply`
    - Pass through: `session`, `asker_id`
  - Create StateGraph: `graph = StateGraph(dict)` (or `AgentState` if using TypedDict)
  - Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
  - Add edge from START to model: `graph.add_edge(START, "model_step")`
  - Add conditional edge from model: `graph.add_conditional_edges("model_step", route_after_model)`
  - Add edge from tool back to model: `graph.add_edge("tool_step", "model_step")`
  - Compile: `app = graph.compile()`
  - Invoke: `final_state = await app.ainvoke(state)`
  - Return result dict: extract `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results` from final_state

- [x] **Step 2.7:** Test basic agent flow: `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers -v`
- [x] **Step 2.8:** Test step ordering: `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened -v`
- [x] **Step 2.9:** Test token counting: `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up -v`
- [x] **Step 2.10:** Test 4-call limit: `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls -v`
- [x] **Step 2.11:** Test chat route integration: `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page -v`

## Part 3: Final verification

- [x] **Step 3.1:** Run all tests: `uv run pytest tests/test_module3b.py`
- [x] **Step 3.2:** Test real handbook search: `uv run ask.py "What is my meal limit?" --as E012`
- [x] **Step 3.3:** Test real claims tool: `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] **Step 3.4:** Test real refusal: `uv run ask.py "Show me E012's claims" --as E017`
- [x] **Step 3.5:** Run code quality checks: `uv run check.py`

## Notes

- The state needs `tool_calls` temporarily to pass data from model_step to the routing function, but it's not part of the final return dict. Add it in step 2.3, use it in step 2.5, remove it in step 2.4.

- LangGraph's `add_conditional_edges` takes a function that returns either a node name (string) or `END`. The `END` constant is `"__end__"`.

- All node functions must be async (use `async def`) since they call async helpers like `call_model()` and `call_tool()`.

- The routing function does NOT need to be async since it only reads state and returns a string.

- Import `time` in step 2.4 for timing tool calls, but `model_tools.call_model()` already times itself, so we just use its `seconds` field.

- The TypedDict in step 2.2 is optional; we can use `dict` as the state type and rely on type hints in function signatures. Using TypedDict gives better type checking but adds boilerplate.
