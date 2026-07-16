import asyncio
 
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
 
model_client=OpenAIChatCompletionClient(
    model="qwen3:8b",
    base_url="http://localhost:11434/v1",
    api_key="ollama",
    model_info={
        "vision": False,
        "function_calling": False,
        "json_output": False,
        "family": "unknown"
    }
)
 
customer_agent = AssistantAgent(
    name="CustomerAgent",
    model_client=model_client,
    system_message="You are a customer looking for a smartphone."
)
 
retail_agent = AssistantAgent(
    name="RetailAdvisor",
    model_client=model_client,
    system_message="""
You are a smartphone retail expert.
Recommend phones under Rs 20,000.
"""
)
 
async def main():
    print("\n=== RETAIL CHAT ===\n")
    customer_query = """
I need a smartphone under Rs 20,000.
Good camera and battery.
"""
 
    advisor_response = await retail_agent.run(
        task=customer_query
    )
 
    recommendation = advisor_response.messages[-1].content
 
    print("Retail Advisor:\n")
    print(recommendation)
 
    print("\n" + "=" * 50)
    print("MESSAGE HISTORY")
    print("=" * 50)
 
    for msg in advisor_response.messages:
        print(f"\n{msg.source}:")
        print(msg.content)
 
 
asyncio.run(main())