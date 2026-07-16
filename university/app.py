from workflow import build_graph
from langchain_core.messages import HumanMessage
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.rule import Rule

console = Console()

graph = build_graph()

console.print(Rule("[bold cyan] University Assistant[/bold cyan]"))
thread_id = Prompt.ask("[bold cyan]Session ID[/bold cyan]", default="student_001")
console.print(Rule())

config = {"configurable": {"thread_id": thread_id}}

while True:
    query = Prompt.ask("[bold green]You[/bold green]")
    if query.lower() in ["exit", "quit"]:
        console.print(Panel("[yellow]Session ended. Goodbye![/yellow]", border_style="yellow"))
        break
    graph.invoke(
        {"messages": [HumanMessage(content=query)]},
        config=config
    )