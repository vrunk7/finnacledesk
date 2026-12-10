# Requirements: Module 3b - Guard and Agent

## Goal

Add a guard that refuses questions about other employees' data before any AI call, and an agent that loops between the AI model and tools to answer questions, with a hard limit of 4 AI calls per message to prevent runaway costs.

## Functional Requirements

**FR1: Guard detects other employee IDs**  
`guard.refusal_for(text, asker_id)` searches the message text for staff IDs in the format E followed by 3 digits (case-insensitive: E012 or e012). If it finds any staff ID other than the asker's, it returns a refusal dict with `{"title": str, "reason": str}`. Otherwise it returns `None`.

**FR2: Refusal format**  
The refusal title and reason are plain language for the employee to read. Example: title "Access denied", reason "You can only view your own expense claims."

**FR3: Guard allows asker's own ID**  
If the message mentions only the asker's own staff ID (or no staff IDs at all), the guard returns `None` and the message proceeds to the agent.

**FR4: Agent is a LangGraph StateGraph**  
`agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with two nodes (model_step and tool_step) and a conditional edge that routes to tool_step after the model requests tools, or ends after the model gives an answer or after 4 AI calls.

**FR5: State structure**  
The agent's state is a dict with these fields: `conversation` (list of `types.Content`), `ai_calls` (int), `steps` (list of step dicts), `tool_results` (list of tool result dicts), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `reply` (str), `session` (the MCP ClientSession), and `asker_id` (str).

**FR6: Model step**  
The model step calls `call_model(state["conversation"], tools)`, appends the model's Content to the conversation, increments `ai_calls`, adds token counts, appends an `ai_step()` to steps, and updates `reply` with the model's text. State is modified in place and the step returns the updated state.

**FR7: Tool step**  
The tool step calls each tool the model requested using `call_tool(session, name, arguments, asker_id)`, appends a `tool_step()` for each call, collects results (or exceptions), appends `{"name": name, "data": result}` to `tool_results`, then appends `tool_reply(calls_and_results)` to the conversation. State is modified in place and the step returns the updated state.

**FR8: Routing edge**  
After the model step: if `ai_calls >= MAX_AI_CALLS`, end. Else if the model requested tools (non-empty `tool_calls` list), route to tool_step. Else end. After tool_step: always route back to model_step.

**FR9: Initial state**  
The agent starts with the employee's message as the first Content in the conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`. All counters start at 0, and lists start empty.

**FR10: Return format**  
The agent returns a dict with `reply` (str, empty if stopped at limit), `steps` (list in chronological order), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), and `tool_results` (list of name/data dicts).

## Guardrails

**G1: Refuse before AI call**  
The guard runs before the agent (enforced by `handler.py` calling `guard.refusal_for()` first). If the guard refuses, `handler.py` returns immediately with a refusal response, so no MCP session is opened and no AI call is made. This is verified by `test_a_refused_message_makes_no_ai_call_and_no_tool_call`.

**G2: Hard limit on AI calls**  
The agent stops after 4 AI calls even if the model keeps requesting tools. This is enforced by the routing edge checking `state["ai_calls"] >= MAX_AI_CALLS` and ending. The edge logic, not the model, controls this. This is tested by `test_the_agent_stops_after_four_ai_calls` with a fake model that requests tools 100 times.

**G3: State changes in nodes only**  
LangGraph ignores state changes made in edges, which would cause the reply and steps to be lost. All state updates (appending to conversation, incrementing counters, building steps) happen inside the two step functions, never in the routing edge. The edge only returns the next node name or END.

**G4: Tool errors go to model**  
If a tool call raises an exception, the tool step catches it and passes it to the model in `tool_reply()` as the tool's result. The model can then explain the error or try a different approach. The agent does not stop on tool errors. This keeps the agent robust when a tool fails.

## How Each Requirement Will Be Tested

- **FR1, FR2, FR3, G1:** `test_the_guard_refuses_another_employees_id` checks "E012's claims" and "e012's claims" are refused. `test_the_guard_lets_through_no_id_or_the_askers_own` checks the asker's own ID and no ID both pass. `test_a_refused_message_makes_no_ai_call_and_no_tool_call` runs a refused message through the full handler and checks the fake model was never called.

- **FR4, FR5, FR9, FR10:** `test_the_agent_calls_the_tool_then_answers` runs the agent with a fake model that asks for tools once then answers. It checks the reply, ai_calls count, and tool_results contain the expected data.

- **FR6, FR7, FR8:** `test_the_steps_are_in_the_order_they_happened` checks the steps list is `["ai", "tool", "ai"]` for a one-tool conversation, proving the model ran, then the tool, then the model again.

- **FR10:** `test_the_tokens_are_added_up` checks that two AI calls with 100 input + 20 output each sum to 200 input, 40 output, 240 total.

- **G2:** `test_the_agent_stops_after_four_ai_calls` gives the agent a fake model that never stops requesting tools, and checks `ai_calls <= 4`.

- **G3:** `test_the_agent_calls_the_tool_then_answers` checks the reply is not empty, which would indicate state was changed in an edge and lost.

- **Integration:** `test_two_messages_in_a_row_through_the_chat_page` sends two messages via the FastAPI route, checking that each opens its own MCP session and completes correctly.

- **Real tools:** `uv run ask.py "What is my meal limit?" --as E012` checks the agent calls `search_handbook` and cites FIN-001. `uv run ask.py "What is the status of my last claim?" --as E017` checks it calls `get_my_expense_claims` and mentions EXP-0033.

- **Real refusal:** `uv run ask.py "Show me E012's claims" --as E017` checks the guard refuses and the steps show only a refusal, no ai or tool.

- **Code quality:** `uv run check.py` runs linters and type checks.

## Out of Scope

Conversation memory across messages, asking the employee follow-up questions, an allow-list of safe requests (e.g., "What are E012's meal limits?" reads policy, not data), and adaptive limits based on tool complexity are in the full build. This module builds only the basic guard and the agent loop.
