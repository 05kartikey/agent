import asyncio
import json
import os
import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console=Console()
 
#Create LLM
 
OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen3:8b"
SERVER_PATH = os.path.join(
    os.path.dirname(__file__),
    "server.py"
)
 
def call_qwen(prompt: str) -> str:
    """
    Send a prompt to the Qwen model running in Ollama.
    Returns the model's response.
    """
    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ],
        "stream": False
    }
    try:
        response = httpx.post(
            OLLAMA_URL,
            json=payload,
            timeout=200
        )
        response.raise_for_status()
        return response.json()["message"]["content"]
    except httpx.ConnectError:
        return (
            "ERROR: Cannot connect to Ollama.\n"
            "Start Ollama using:\n"
            "ollama serve"
        )
    except Exception as e:
        return f"ERROR: {e}"

async def discover_tools(session: ClientSession) -> dict:
    """
    Discover all available tools from the MCP server.
    Returns a dictionary containing
    tool name -> tool description.
    """
    tools_result = await session.list_tools()
    tool_map = {}
    for tool in tools_result.tools:
        tool_map[tool.name] = (
            tool.description
            if tool.description
            else "No Description"
        )
    return tool_map

def decide_tools(query: str, available_tools: dict) -> list:
    tools_description = "\n".join(
        f"{i+1}. {name}: {description}"
        for i, (name, description)
        in enumerate(available_tools.items())
    )
    prompt = f"""
    You are an Insurance AI Assistant.
    Available Tools:
    {tools_description}
    Available Customer IDs:
    C001
    C002
    C003
    Available Policy IDs:
    P1001
    P1002
    P1003
    Available Claim IDs:
    CL001
    CL002
    CL003
    CL004
    User Question:
    {query}
    IMPORTANT
    Return ONLY JSON.
    No explanation.
    No markdown.
    Always return a JSON array.
    Example
    [
        {{
            "tool":"get_claim_status",
            "input": {{
                "claim_id":"CL001"
            }}
        }}
    ]
    """
    raw = call_qwen(prompt)
    console.print("\n[cyan]RAW QWEN RESPONSE[/cyan]")
    console.print(raw)
    cleaned = (
        raw.strip()
        .replace("```json", "")
        .replace("```", "")
        .strip()
    )
    try:
        result = json.loads(cleaned)
        if isinstance(result, dict):
            result = [result]
        if not isinstance(result, list):
            return []
        tool_calls = []
        for item in result:
            if isinstance(item, dict):
                tool_calls.append(item)
        return tool_calls
    except Exception as e:
        console.print(f"[red]JSON Error:[/red] {e}")
        console.print(cleaned)
        return []
    
async def execute_tools_via_mcp(session: ClientSession,tool_calls: list) -> list:
    results = []
    for call in tool_calls:
        if not isinstance(call, dict):
            console.print(
                f"[red]Invalid Tool Call:[/red] {call}"
            )
            continue
        tool_name = call.get("tool", "")
        tool_input = call.get("input", {})
        if not tool_name:
            console.print(
                "[red]Tool name missing[/red]"
            )
            continue
        console.print(
            f"[blue]Calling MCP Tool:[/blue] "
            f"{tool_name} {tool_input}"
        )
        try:
            result = await session.call_tool(
                tool_name,
                arguments=tool_input
            )
            texts = []
            if hasattr(result, "content"):
                for item in result.content:
                    if hasattr(item, "text"):
                        texts.append(item.text)
            output = (
                " ".join(texts)
                if texts
                else "(No Output)"
            )
            console.print(
                f"[green]Tool Result:[/green] {output}"
            )
            results.append(
                {
                    "tool": tool_name,
                    "input": tool_input,
                    "output": output
                }
            )
        except Exception as e:
            console.print(
                f"[red]Tool Error:[/red] {e}"
            )
            results.append(
                {
                    "tool": tool_name,
                    "input": tool_input,
                    "error": str(e)
                }
            )
    return results

def synthesize_answer(query: str,tool_results: list) -> str:
    """
    Generate a natural language answer
    using the tool results.
    """
    results_text = json.dumps(
        tool_results,
        indent=2
    )
    prompt = f"""
    Original Customer Question:
    {query}
    Tool Results:
    {results_text}
    Write a professional customer response.
    Requirements
    1. Use only the tool results.
    2. Include important values.
    3. Keep response between 2-4 sentences.
    4. Do not mention JSON.
    5. Do not mention MCP.
    6. Answer naturally.
    """
    return call_qwen(prompt)

async def run_insurance_agent(queries: list):
    server_params = StdioServerParameters(
        command="python",
        args=[SERVER_PATH]
    )
    console.print(
        "[cyan]Launching MCP Server...[/cyan]"
    )
    async with stdio_client(
        server_params
    ) as (read, write):
        async with ClientSession(
            read,
            write
        ) as session:
            # MCP Handshake
            await session.initialize()
            console.print(
                "[green]Connected to MCP Server[/green]"
            )
            # Discover Tools
            available_tools = await discover_tools(
                session
            )
            table = Table(
                title="Available MCP Tools"
            )
            table.add_column("Tool")
            table.add_column("Description")
            for name, description in available_tools.items():
                table.add_row(
                    name,
                    description
                )
            console.print(table)
            # Process Queries
            for query in queries:
                console.print(
                    f"\nCustomer Query: {query}"
                )
                tool_calls = decide_tools(
                    query,
                    available_tools
                )
                if not tool_calls:
                    answer = call_qwen(query)
                    console.print(
                        Panel(answer)
                    )
                    continue
                tool_results = await execute_tools_via_mcp(
                    session,
                    tool_calls
                )
                answer = synthesize_answer(
                    query,
                    tool_results
                )
                console.print(
                    Panel(
                        answer,
                        title="Final Answer"
                    )
                )

DEMO_QUERIES = [
    "What is the status of claim CL001?",
    "Is there any fraud risk on claim CL003?",
    "How much premium does customer C001 owe?",
    "Show me the details for policy P1002",
    "Please renew policy P1003",
    "Tell me about customer C002 and their policy",
    "Run a fraud check on claim CL002 and show me the claim status too"
]

if __name__ == "__main__":
    console.print()
    console.print(
        "[bold magenta]====== INSURANCE MCP CAPSTONE ======[/bold magenta]"
    )
    console.print(
        "[cyan]Checking Ollama Connection...[/cyan]"
    )
    test = call_qwen("Reply only with OK")
    if "ERROR" in test:
        console.print(
            Panel(
                test,
                title="Ollama Error",
                border_style="red"
            )
        )
        console.print(
            "\nStart Ollama first:"
        )
        console.print(
            "ollama serve"
        )
        console.print(
            "Then pull model:"
        )
        console.print(
            "ollama pull qwen3:8b"
        )
        exit(1)
    console.print(
        "[green]Ollama Connected Successfully[/green]"
    )
    asyncio.run(
        run_insurance_agent(
            DEMO_QUERIES
        )
    )
    console.print()
    console.print(
        "[bold yellow]======= CAPSTONE COMPLETED =======[/bold yellow]"
    )