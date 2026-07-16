from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.markdown import Markdown

console = Console()

def stream_response(llm, prompt, title, border_style):
    full = ""
    with Live(Panel(Markdown(""), title=title, border_style=border_style, padding=(1,2)), refresh_per_second=15, console=console) as live:
        for chunk in llm.stream(prompt):
            full += chunk.content
            live.update(Panel(Markdown(full), title=title, border_style=border_style, padding=(1,2)))
    return full
