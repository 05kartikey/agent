from typing import TypedDict
from langgraph.graph import StateGraph
from langchain_ollama import ChatOllama
from rich.console import Console
from rich.panel import Panel

console = Console()

llm=ChatOllama(model="qwen3:8b",temperature=0)

class SupportState(TypedDict):
    query: str
    category: str
    answer: str

def classify(state: SupportState):
    prompt = f"""
                You are a customer support classifier.
                Classify the customer query into exactly ONE category.
                Query:
                {state["query"]}
                Rules:
                - Reply with ONLY one word
                - billing
                - technical
                - general
                Category meanings:
                billing:
                payment, refund, invoice, charges, subscription
                technical:
                error, crash, login issue, bug, installation problem
                general:
                hours, policies, information, discounts, location
                Output:
                """
    result=llm.invoke(prompt)
    category=result.content.strip().lower()

    valid_categories = ["billing", "technical", "general"]
    if category not in valid_categories:
        category = "general"
    state["category"] = category

    console.print(Panel(f"Query: {state['query']}\nCategory: {state['category']}", title="Classification Result", style="bold green"))
    return state

def billing_agent(state: SupportState):
    state["answer"]=(
        "💳 BILLING SUPPORT\n\n"
        "Your request has been forwarded to the Billing Team.\n"
        "Common issues handled:\n"
        "- Refund requests\n"
        "- Invoice disputes\n"
        "- Payment failures\n"
        "- Subscription charges\n\n"
        "Expected Resolution Time: 24-48 Hours"
    )
    return state

def technical_agent(state: SupportState):
    state["answer"] = (
        "🔧 TECHNICAL SUPPORT\n\n"
        "Your issue has been assigned to the Technical Team.\n"
        "Please provide:\n"
        "- Device type\n"
        "- Operating system\n"
        "- Error screenshot\n"
        "- Steps to reproduce\n\n"
        "Expected Resolution Time: 2-4 Hours"
    )
    return state

def general_agent(state: SupportState):
    state["answer"] = (
        "ℹ️ GENERAL SUPPORT\n\n"
        "Thank you for contacting us.\n"
        "Our support team will assist you shortly.\n\n"
        "Business Hours:\n"
        "Mon-Fri : 9 AM - 6 PM IST"
    )
    return state

def router(state: SupportState):
    return state["category"]

builder=StateGraph(SupportState)
builder.add_node("classify", classify)
builder.add_node("billing", billing_agent)
builder.add_node("technical", technical_agent)
builder.add_node("general", general_agent)

builder.set_entry_point("classify")
builder.add_conditional_edges("classify", router, {
    "billing": "billing",
    "technical": "technical",
    "general": "general"
})

builder.set_finish_point("billing")
builder.set_finish_point("technical")
builder.set_finish_point("general")

graph=builder.compile()


test_queries = [
"My payment failed yesterday and I was charged twice",

"The application crashes every time I login",

"What are your office hours?",

"I need a refund for my subscription",

"Password reset email never arrives",

"Do you offer student discounts?"
]
    
for query in test_queries:
    result=graph.invoke({"query": query, "category": "", "answer": ""})
    console.print(result["answer"], style="bold yellow")