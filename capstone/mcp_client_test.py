import asyncio
import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_PATH=os.path.join(os.path.dirname(__file__),"mcp_server.py")

async def main():
    import sys
    server_params=StdioServerParameters(
        command=sys.executable,args=[SERVER_PATH],env=os.environ.copy()
    )
    print("Starting server...")
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            #1. HANDSHAKE
            await session.initialize()
            print("Server initialized. Listing tools...")
            #2. DISCOVERY
            tools_result=await session.list_tools()
            print(f"Discovered {len(tools_result.tools)} tools:")
            for t in tools_result.tools:
                print(f"- {t.name}: {t.description}")
            print("Listing resources...")

            resources_result=await session.list_resources()
            print(f" Resources: {[r.uri for r in resources_result.resources] if resources_result.resources else 'None'}")

            prompt_result=await session.list_prompts()
            print(f" Prompts: {[p.name for p in prompt_result.prompts]}\n")

            #3. INVOCATION
            print("call_tool - a real call to api.github.com to list contributors for a repo")
            result=await session.call_tool("search_repositories",arguments={"query":"agentic ai framework"})

            for item in result.content:
                if hasattr(item,"text"):
                    print(item.text)

if __name__=="__main__":
    asyncio.run(main())