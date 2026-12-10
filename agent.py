"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import Literal

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


async def model_step(state: dict) -> dict:
    """Call the AI model and update the state with its response."""
    # Get the list of available tools
    tools = await list_tools(state["session"])
    
    # Call the model with the conversation so far
    result = await call_model(state["conversation"], tools)
    
    # Append the model's content to the conversation (must keep Gemini's exact Content object)
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Add token usage
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Update reply with the model's text
    state["reply"] = result["text"]
    
    # Append the AI step to the steps list
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Store tool_calls temporarily for the routing function
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tool_step(state: dict) -> dict:
    """Call the requested tools and update the state with their results."""
    tool_calls = state.get("tool_calls", [])
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            # Call the MCP tool with the asker_id in metadata
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            # If the tool fails, pass the error to the model
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Append the tool step to the steps list
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # If successful, add to tool_results (exceptions don't go in tool_results)
        if not isinstance(result, Exception):
            state["tool_results"].append({"name": call.name, "data": result})
        
        # Collect for tool_reply (which accepts both results and exceptions)
        calls_and_results.append((call, result))
    
    # Append the tool results to the conversation as a tool_reply message
    state["conversation"].append(tool_reply(calls_and_results))
    
    # Remove tool_calls from state (cleanup, no longer needed)
    state.pop("tool_calls", None)
    
    return state


def route_after_model(state: dict) -> Literal["tool_step", "__end__"]:
    """Decide where to go after the model step: to tools, or end."""
    # If we've reached the AI call limit, stop
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # If the model requested tools, go to tool_step
    if state.get("tool_calls"):
        return "tool_step"
    
    # Otherwise, the model gave a final answer, so end
    return END


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Initialize the state
    state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "session": session,
        "asker_id": asker_id,
    }
    
    # Build the LangGraph StateGraph
    graph = StateGraph(dict)
    
    # Add the two nodes (steps)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    
    # Add edge from START to model_step
    graph.add_edge(START, "model_step")
    
    # Add conditional edge from model_step (routes to tool_step or END)
    graph.add_conditional_edges("model_step", route_after_model)
    
    # Add edge from tool_step back to model_step
    graph.add_edge("tool_step", "model_step")
    
    # Compile the graph
    app = graph.compile()
    
    # Run the graph
    final_state = await app.ainvoke(state)
    
    # Extract and return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

