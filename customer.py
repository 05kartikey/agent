from typing import TypedDict
from langgraph.graph import StateGraph,END
class CustomerState(TypedDict):
    query: str
    intent: str
    response: str

def detect_intent(State: CustomerState):
    query = State['query']
    if "track" in query.lower():
        State['intent'] = 'track_order'
    elif "return" in query.lower():
        State['intent'] = 'refund'
    elif "cancel" in query.lower():
        State['intent'] = 'cancel_order'
    else:
        State['intent'] = 'general_inquiry'
    return State

def route(State: CustomerState):
    return State['intent']

def track_order(State: CustomerState):
    State['response'] = "Your order is on the way!"
    return State

def refund(State: CustomerState):
    State['response'] = "Your refund has been processed."
    return State

def cancel_order(State: CustomerState):
    State['response'] = "Your order has been cancelled."
    return State

def general_inquiry(State: CustomerState):
    State['response'] = "Thank you for your inquiry. We will get back to you soon."
    return State

builder = StateGraph(CustomerState)
builder.add_node("detect_intent", detect_intent)
builder.add_node("track_order", track_order)
builder.add_node("refund", refund)
builder.add_node("cancel_order", cancel_order)
builder.add_node("general_inquiry", general_inquiry)


builder.set_entry_point("detect_intent")
builder.add_conditional_edges("detect_intent", route, {
    "track_order": "track_order",
    "refund": "refund",
    "cancel_order": "cancel_order",
    "general_inquiry": "general_inquiry"
})
builder.add_edge("track_order", END)
builder.add_edge("refund", END)
builder.add_edge("cancel_order", END)
builder.add_edge("general_inquiry", END)


graph_builder = builder.compile()
result = graph_builder.invoke({"query": "cancel my order"})
for key, value in result.items():
    print(f"{key}: {value}")