from llm import llm
from langchain_core.messages import AIMessage
from knowledge_base.admission_kb import ADMISSION_KB
from stream_utils import stream_response

def admission_agent(state):
    ques = state["messages"][-1].content
    context = "\n".join(ADMISSION_KB.values())
    prompt = f"""You are a university admission officer.
Use ONLY the information below.
Information:
{context}
Question:
{ques}
Answer clearly and accurately.
"""
    result = stream_response(llm, prompt, "[bold green] Admission[/bold green]", "green")
    return {**state, "messages": [AIMessage(content=result)]}