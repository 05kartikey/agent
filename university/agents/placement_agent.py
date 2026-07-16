from llm import llm
from knowledge_base.placement_kb import PLACEMENT_KB
from langchain_core.messages import AIMessage
from stream_utils import stream_response

def placement_agent(state):
    ques = state["messages"][-1].content
    context = "\n".join(PLACEMENT_KB.values())
    prompt = f"""You are a university placement officer.
Use ONLY the information below.
Information:
{context}
Question:
{ques}
Answer clearly and accurately.
"""
    result = stream_response(llm, prompt, "[bold yellow] Placement[/bold yellow]", "yellow")
    return {**state, "messages": [AIMessage(content=result)]}