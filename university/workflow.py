from langgraph.graph import StateGraph, END
from state import State
from extractor_profile import extract_profile
from classifier import classify_query
from agents.admission_agent import admission_agent
from agents.hostel_agent import hostel_agent
from agents.acadmic_agent import academic_agent
from agents.placement_agent import placement_agent
from agents.memory import memory_agent
from memory.checkpoint import memory

AGENT_MAP = {
    "admission": admission_agent,
    "hostel":    hostel_agent,
    "academic":  academic_agent,
    "placement": placement_agent,
    "memory":    memory_agent,
}

def multi_agent(state):
    for category in state["query_categories"]:
        agent = AGENT_MAP.get(category)
        if agent:
            state = agent(state)
    return state

def build_graph():
    builder = StateGraph(State)
    builder.add_node("extract_profile", extract_profile)
    builder.add_node("classify_query", classify_query)
    builder.add_node("multi_agent", multi_agent)

    builder.set_entry_point("extract_profile")
    builder.add_edge("extract_profile", "classify_query")
    builder.add_edge("classify_query", "multi_agent")
    builder.add_edge("multi_agent", END)

    return builder.compile(checkpointer=memory)