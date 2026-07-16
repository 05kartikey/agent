from llm import llm
from langchain_core.messages import AIMessage
from knowledge_base.acadmic_kb import ACADEMIC_KB
from stream_utils import stream_response

def academic_agent(state):
    ques = state["messages"][-1].content
    context = "\n".join(ACADEMIC_KB.values())
    prompt = f"""You are a university academic advisor.
Use ONLY the information below.
Information:
{context}
Question:
{ques}
Answer clearly and accurately.
"""
    result = stream_response(llm, prompt, "[bold cyan] Academic[/bold cyan]", "cyan")
    return {**state, "messages": [AIMessage(content=result)]}