"""
Multimodal Agent for LangGraph
Router node classifies intent -> conditional nodes handle specific tasks
each node can call an LLM or a tool (MCP server) to perform actions
"""

import os
import json
import asyncio
from mcp_bridge import mcp_session, discover_openai_tools, call_mcp_tool
from model_client import get_client_and_Model, check_connection
from typing import TypedDict, Optional
from langgraph.graph import StateGraph

client, model, backend = get_client_and_Model()

class State(TypedDict):
    query: str
    history: list
    category: str
    tool_calls: list
    tool_calls_made: list
    answer: str

def classify_intent(state: State) -> State:

    prompt=(
        "Classify this Github-related query into one of the following categories: \n"
        "repo_info,issue_triage,release_notes\n\n"
        "repo_info= general repo stats, search, contributors\n"
        "issue_triage= anything about open issues\n"
        "release_notes= anything about latest release/version\n\n"
        f"Query: {state['query']}\n\n Reply with one of the three words."
    )
    # amazonq-ignore-next-line
    result= client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=10,
    )
    category = result.choices[0].message.content.strip().lower() if result.choices[0].message.content else "repo_info"
    valid_categories = ["repo_info", "issue_triage", "release_notes"]
    state['category'] = category if category in valid_categories else "repo_info"
    print(f"Classified query '{state['query']}' as category '{state['category']}'")
    return state

def route(state: State) -> str:
    return state['category']

# SHARED SPECIALIST LOGIC: Each specialist node run its own scoped ReAct mini loop, calling LLM and MCP tools as needed, until it produces an answer or fails.

async def _run_specialist(state: State, persona: str, allowed_tools: set[str]) :
    """
    every speacialist shares one real MCP session but is restricted to its own subset of tools - this is what makes it a 'specialist' rather than just three copies of the same general agent
    """
    async with mcp_session() as session:
        # discover tools available to this specialist
        all_tools = await discover_openai_tools(session)
        scoped_tools=[ t for t in all_tools if t['function']['name'] in allowed_tools ]

        messages=[{"role": "system", "content": persona}] + state['history'] + [{"role": "user", "content": state['query']}]
        # amazonq-ignore-next-line
        response= client.chat.completions.create(
            model=model,
            messages=messages,
            tools=scoped_tools,
            tool_choice="auto",
            max_tokens=1024,
        )
        msg=response.choices[0].message

        if response.choices[0].finish_reason == "tool_calls" and msg.tool_calls:
            for tc in msg.tool_calls:
                args = json.loads(tc.function.arguments)
                label = persona.split()[2] if len(persona.split()) > 2 else persona.split()[0]
                print(f"    [{label}]{tc.function.name} called with args: {args}")
                tool_result = await call_mcp_tool(session, tc.function.name, args)
                state["tool_calls_made"].append({"tool": tc.function.name, "args": args, "result": tool_result})
            #Second pass: synthesize a final answer after tool calls
            follow_up=messages + [{"role": "assistant", "content": msg.content or "", "tool_calls": [tc.model_dump() for tc in msg.tool_calls]}]+[{"role": "tool", "tool_call_id": tc.id, "content": call["result"]} for tc,call in zip(msg.tool_calls, state["tool_calls_made"][-len(msg.tool_calls):])]

            # amazonq-ignore-next-line
            final=client.chat.completions.create(
                model=model,
                messages=follow_up,
                max_tokens=1024,
            )
            state["answer"] = final.choices[0].message.content or ""
        else:
            state["answer"] = msg.content or ""
        state["history"].append({"role": "user", "content": state["query"]})
        state["history"].append({"role": "assistant", "content": state["answer"]})
    return state

def repo_analyst_node(state: State) -> State:
    """
    Specialist node for repo_info category
    """
    persona = "You are a Repo Analyst. Use search_repositories or get_repo_details or list_contributors to answer with real,current GitHub data. If you need to call a tool, do so. If you can't answer, say 'I don't know'."
    # amazonq-ignore-next-line
    return asyncio.run(_run_specialist(state, persona, {"search_repositories", "get_repo_details", "list_contributors"}))

def issue_triage_node(state: State) -> State:
    """
    Specialist node for issue_triage category
    """
    persona = "You are an Issue Triage Specialist. Use list_open_issues to answer with real,current GitHub data. If you need to call a tool, do so. If you can't answer, say 'I don't know'."
    # amazonq-ignore-next-line
    return asyncio.run(_run_specialist(state, persona, {"list_open_issues"}))

def release_notes_node(state: State) -> State:
    """
    Specialist node for release_notes category
    """
    persona = "You are a Release Notes Specialist. Use get_latest_release to answer with real,current GitHub data. If you need to call a tool, do so. If you can't answer, say 'I don't know'."
    # amazonq-ignore-next-line
    return asyncio.run(_run_specialist(state, persona, {"get_latest_release"}))


#build the graph

builder=StateGraph(State)

builder.add_node("classify_intent", classify_intent)
builder.add_node("repo_info", repo_analyst_node)
builder.add_node("issue_triage", issue_triage_node)
builder.add_node("release_notes", release_notes_node)

builder.add_conditional_edges("classify_intent", route, {
    "repo_info": "repo_info",
    "issue_triage": "issue_triage",
    "release_notes": "release_notes"
})

builder.set_entry_point("classify_intent")
builder.set_finish_point("repo_info")
builder.set_finish_point("issue_triage")
builder.set_finish_point("release_notes")

graph=builder.compile()


def main():
    if not check_connection(client, model, backend):
        print("Error: Unable to connect to the model backend. Please check your configuration.")
        return
    print("LangGraph Agent is ready. Type your query (or 'exit' to quit):")
    history = []
    while True:
        user_input = input("Your query: ").strip()
        if user_input.lower() == "exit" or user_input.lower() == "quit":
            break
        if not user_input:
            print("Please enter a valid query.")
            continue
        result=graph.invoke({"query": user_input, "history": history, "category": "", "tool_calls": [], "tool_calls_made": [], "answer": ""})
        history = result["history"]
        print(f"Answer: [{result['category']}] {result['answer']}")
if __name__ == "__main__":
    main()