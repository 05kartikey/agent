from typing import TypedDict, Annotated
from langgraph.graph import StateGraph
from langgraph.checkpoint.sqlite import SqliteSaver
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph.message import add_messages
from rich.console import Console
from rich.panel import Panel
import sqlite3
import os

console = Console()
llm=ChatOllama(model="qwen3:8b",temperature=0.3)

db_path="memory.db"

class Chatstate(TypedDict):
    messages: Annotated[list,add_messages]

def chat_node(state: Chatstate) -> Chatstate:
    """Receives the full message history, generates a response.
    The checkpointer saves the updated state to SQLite automatically."""
    system = (
        "You are a helpful, friendly AI assistant with perfect memory. "
        "You remember everything the user has told you in this conversation. "
        "Refer to past information naturally when relevant."
    )
    history_text=""
    for msg in state["messages"][:-1]:
        if hasattr(msg, "content"):
            role="User" if isinstance(msg, HumanMessage) else "Assistant"
            history_text+=role+": "+msg.content+"\n"
    current_msg=state["messages"][-1].content

    prompt=f"{system}\n\nConversation history:\n{history_text}\nUser: {current_msg}\nAssistant:"
    response=llm.invoke(prompt)
    return{"messages": [AIMessage(content=response.content.strip())]}

def build_graph_with_memory(db_path: str) -> StateGraph:
    """
    Creates the graph and attaches a SQLite checkpointer.
    The checkpointer intercepts every state update and saves it to disk.
    """
    builder=StateGraph(Chatstate)
    builder.add_node(chat_node)
    builder.set_entry_point("chat_node")
    builder.set_finish_point("chat_node")
    # Attach a SQLite checkpointer to the graph

    conn=sqlite3.connect(db_path,check_same_thread=False)
    saver=SqliteSaver(conn)

    graph=builder.compile(checkpointer=saver)
    return graph

def show_chat_history(db_path: str,thread_id: str):
    """
    Directly reads the chat history from the SQLite database and displays it in a rich panel.
    """
    if not os.path.exists(db_path):
        console.print(Panel("[orange]Database file does not exist[/orange]", title="Chat History"))
        return
    try:
        conn=sqlite3.connect(db_path)
        cursor=conn.cursor()
        cursor.execute("SELECT state FROM chat_state WHERE type='table'")
        tables=[row[0] for row in cursor.fetchall()]
        console.print(Panel(f"[green]Chat History for Thread {thread_id}:[/green]\n{chr(10).join(tables)}", title="Chat History"))
        conn.close()
    except sqlite3.Error as e:
        console.print(Panel(f"[red]Error reading from database: {e}[/red]", title="Chat History"))
        return
    
console.print(Panel("[green]Chatbot is ready! Type your messages below. Type 'exit'or 'quit' to quit.[/green]", title="Chatbot"))
console.print(f"[dim]Database path: {os.path.abspath(db_path)}[/dim]")

thread_id_input=console.input("[bold cyan]Enter Thread ID: [/bold cyan]").strip()
thread_id=thread_id_input if thread_id_input else "user_001"

graph=build_graph_with_memory(db_path)
config={"configurable": {"thread_id": thread_id}}

while True:
        user_input = console.input("[bold cyan]You: [/bold cyan]").strip()
        if not user_input:
            continue
        if user_input.lower() in ["quit", "exit"]:
            console.print(f"[yellow]Conversation saved to {db_path}. See you next time![/yellow]")
            break
        result = graph.invoke(
            {"messages": [HumanMessage(content=user_input)]},
            config=config
        )
        last_message = result["messages"][-1]
        console.print(Panel(
            last_message.content,
            title=f"[bold green]Assistant (thread: {thread_id})[/bold green]",
            border_style="green"
        ))
        console.print(f"\n[dim]Memory file location: {os.path.abspath(db_path)}[/dim]")