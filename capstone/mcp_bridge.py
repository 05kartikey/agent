import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import json
from contextlib import asynccontextmanager

SERVER_PATH=os.path.join(os.path.dirname(__file__),"mcp_server.py")

@asynccontextmanager
async def mcp_session():
    """
    Create a client session to interact with the MCP server.
    """
    server_params=StdioServerParameters(
        command="python",args=[SERVER_PATH],env=os.environ.copy())
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session

async def discover_openai_tools(session: ClientSession) -> dict:
    """
    Discover tools from the MCP server and format them for OpenAI function calling.
    """
    tools_result=await session.list_tools()
    openai_tools=[]
    for tool in tools_result.tools:
        openai_tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema or {"type": "object", "properties": {}}
            },
        })
    return openai_tools

async def call_mcp_tool(session: ClientSession, name: str, arguments: dict) -> str:
    """
    Call a specific tool on the MCP server and return the result.
    """
    result=await session.call_tool(name, arguments=arguments)
    texts=[item.text for item in result.content if hasattr(item, "text")]
    return "\n".join(texts) if texts else "No text result returned from the tool."