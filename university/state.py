from typing import TypedDict, Optional, Annotated, List
from langgraph.graph.message import add_messages

class State(TypedDict):
    messages: Annotated[list, add_messages]
    student_name: Optional[str]
    reg_no: Optional[str]
    dept: Optional[str]
    query_categories: List[str]
    kb_context: str