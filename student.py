from typing import TypedDict
from langgraph.graph import StateGraph

class state(TypedDict):
    name: str
    marks: int
    grade: str
    feedback: str
    result: str

def calculate_grade(State: state):
    marks = State['marks']
    if marks >= 90:
        State['grade'] = 'A'
    elif marks >= 80:
        State['grade'] = 'B'
    elif marks >= 70:
        State['grade'] = 'C'
    else:
        State['grade'] = 'F'
    return State

def generate_feedback(State: state):
    grade = State['grade']
    
    feedback_dict = {
        'A': 'Excellent work!',
        'B': 'Good job!',
        'C': 'You can do better.',
        'F': 'Needs improvement.'
    }
    return{"feedback":feedback_dict[grade]}

def pass_fail(State: state):
    marks = State['marks']
    if marks >= 40:
        State['result'] = 'Pass'
    else:
        State['result'] = 'Fail'
    return State


builder = StateGraph(state)
builder.add_node("calculate_grade", calculate_grade)
builder.add_node("generate_feedback", generate_feedback)
builder.add_node("pass_fail", pass_fail)
builder.set_entry_point("calculate_grade")
builder.set_finish_point("pass_fail")
builder.add_edge("calculate_grade", "generate_feedback")
builder.add_edge("generate_feedback", "pass_fail")
graphbuilder = builder.compile()
result = graphbuilder.invoke({"name": "Alice", "marks": 95})
print(result)
