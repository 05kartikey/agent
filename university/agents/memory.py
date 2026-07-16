from langchain_core.messages import AIMessage
from stream_utils import stream_response
from llm import llm

def memory_agent(state):
    name = state.get("student_name")
    query = state["messages"][-1].content
    context = f"Student name: {name.title()}" if name else "Student name: unknown"
    prompt = f"""You are a helpful university assistant with memory of the student.
{context}
Answer the following question naturally:
{query}
"""
    result = stream_response(llm, prompt, "[bold white] Assistant[/bold white]", "white")
    return {**state, "messages": [AIMessage(content=result)]}