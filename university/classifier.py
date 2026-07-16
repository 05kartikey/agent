from llm import llm
from state import State
from rich.console import Console
import json

console = Console()

ROUTE_STYLES = {
    "admission":  ("bold green",   " Admission"),
    "hostel":     ("bold magenta", " Hostel"),
    "placement":  ("bold yellow",  " Placement"),
    "academic":   ("bold cyan",    " Academic"),
    "memory":     ("bold white",   " Memory"),
}

KEYWORDS = {
    "memory":    ["what is my name", "my name", "who am i", "myself", "tell me about me", "do you know me", "remember me"],
    "admission": ["fee", "fees", "admission", "course", "eligibility", "application", "entrance", "b.tech", "m.tech"],
    "hostel":    ["hostel", "room", "mess", "wifi", "curfew", "facility", "facilities"],
    "placement": ["placement", "package", "salary", "company", "companies", "internship", "eligible for place"],
    "academic":  ["attendance", "gpa", "grade", "semester", "credit", "backlog"],
}

def classify_query(state):
    query = state["messages"][-1].content.lower()
    detected = []

    for category, words in KEYWORDS.items():
        if any(word in query for word in words):
            detected.append(category)

    if not detected:
        detected = ["memory"]

    for cat in detected:
        style, label = ROUTE_STYLES[cat]
        console.print(f"[{style}]⟶ Routed to {label}[/{style}]")

    state["query_categories"] = detected
    return state