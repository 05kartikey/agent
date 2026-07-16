from llm import llm
from langchain_core.messages import AIMessage
from knowledge_base.hostel_kb import HOSTEL_KB
from stream_utils import stream_response

def hostel_agent(state):
    ques = state["messages"][-1].content
    context = "\n".join(HOSTEL_KB.values())
    prompt = f"""You are a university hostel officer.
Use ONLY the information below.
Information:
{context}
Question:
{ques}
Answer clearly and accurately.
"""
    result = stream_response(llm, prompt, "[bold magenta] Hostel[/bold magenta]", "magenta")
    return {**state, "messages": [AIMessage(content=result)]}