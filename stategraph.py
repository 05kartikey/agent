from typing import TypedDict
from langgraph.graph import StateGraph,START,END
class AgentState(TypedDict):
    message: str

def greet(State: AgentState):
    print(State['message'])
    return State

graph_builder = StateGraph(AgentState)
graph_builder.add_node("greet", greet)
graph_builder.add_edge(START,"greet")
graph_builder.add_edge("greet", END)

graph=graph_builder.compile()

result=graph.invoke({"message": "Hello, World!"})
print(result)