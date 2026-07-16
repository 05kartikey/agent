"""
Model + Tools + Memory + Human-in-loop (HITL) agent core. 

flow:
User -> LLM(reason) -> select tool -> Human Approval -> MCP Tool -> GitHub API -> LLM(response)
"""
import json
import asyncio

from model_client import get_client_and_Model, check_connection
from mcp_bridge import mcp_session, discover_openai_tools, call_mcp_tool

SYSTEM_PROMPT=(
    "you are an agentic AI framework that answers questions about GitHub "
    "repositories using real, live tools. Always use a tool to look up facts "
    "instead of guessing. Remember repo names mentioned earlier in the conversation so the user doesn't have to repeat them. "
)

class AgentCore:
    def __init__(self):
        self.client, self.model, self.backend = get_client_and_Model()
        self.history=[]

    async def ask(self, user_input: str, max_loops: int = 4 ) -> str:
        self.history.append({"role": "user", "content": user_input})
        async with mcp_session() as session:
            #discover MCP tools Dynamically
            tools=await discover_openai_tools(session)
            for _ in range(max_loops):
                messages=[{"role": "system", "content": SYSTEM_PROMPT}] + self.history
                
                response=self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=tools,
                    tool_choice="auto",
                    max_tokens=1024,
                )

                msg=response.choices[0].message
                finish_reason=response.choices[0].finish_reason

                #no tool selected, just return the message
                if finish_reason != "tool_calls" or not msg.tool_calls:
                    self.history.append({"role": "assistant", "content": msg.content or ""})
                    return msg.content or ""
                
                #store assistant tool request in history
                self.history.append({"role": "assistant",
                                     "content": msg.content or "",
                                     "tool_calls": [
                                         tc.model_dump() for tc in msg.tool_calls
                                     ]})
                
                #execute each tool requested by the LLM
                for tool_call in msg.tool_calls:
                    args=json.loads(tool_call.function.arguments)
                    print(f"LLM requested tool: {tool_call.function.name} with args: {args}")
                    approval=input(f"Approve tool call '{tool_call.function.name}' with args {args}? (y/n): ").strip().lower()
                    if approval != "y":
                        print(f"Tool call '{tool_call.function.name}' not approved. Skipping.")
                        self.history.append({"role": "tool", "tool_call_id": tool_call.id, "content": "Tool call not approved by user."})
                        continue

                    print(f"Calling tool '{tool_call.function.name}' with args: {args}")
                    result=await call_mcp_tool(session, tool_call.function.name, args)
                    print(f"Tool '{tool_call.function.name}' returned: {result}")

                    self.history.append({"role": "tool", "tool_call_id": tool_call.id, "content": result})

        return "I wasn't able to provide a complete answer within the allowed number of loops. Please try again or refine your question."

async def main():
    agent=AgentCore()
    if not check_connection(agent.client, agent.model, agent.backend):
        print("Failed to connect to the LLM backend. Exiting.")
        return
    print("AgentCore initialized. You can start asking questions about GitHub repositories.")
    print(f"Using LLM backend: {agent.backend}, model: {agent.model}")
    print("Type 'exit' or 'quit' to quit.")

    while True:
        user_input=input("\nYou: ").strip()
        if user_input.lower() in ['exit', 'quit']:
            print("Exiting. Goodbye!")
            break
        if not user_input:
            print("Please enter a valid question.")
            continue

        answer=await agent.ask(user_input)
        print(f"\nAgent: {answer}")

if __name__=="__main__":
    asyncio.run(main())