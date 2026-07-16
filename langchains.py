from typing import List
from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import create_tool_calling_agent, AgentExecutor

@tool
def attendance_calculator(total_classes: int, attended_classes: int) -> str:
    """Calculates attendance percentage and determines exam eligibility.
    Inputs: total_classes (int), attended_classes (int)."""
    percentage = (attended_classes / total_classes) * 100
    status = "Eligible for Exam" if percentage >= 75 else "Not Eligible for Exam"
    return f"Attendance Percentage: {percentage:.1f}%. Status: {status}"

@tool
def result_calculator(marks: List[float]) -> str:
    """Calculates average marks, grade, and pass/fail status.
    Inputs: marks (list of exactly 5 floats)."""
    average = sum(marks) / 5
    if average >= 90:
        grade = "A"
    elif average >= 75:
        grade = "B"
    elif average >= 60:
        grade = "C"
    else:
        grade = "D"
    status = "Pass" if average >= 50 else "Fail"
    return f"Average Marks: {average:.1f}, Grade: {grade}, Status: {status}"

@tool
def fee_balance_calculator(total_course_fee: float, amount_paid: float) -> str:
    """Calculates the pending fee amount.
    Inputs: total_course_fee (float), amount_paid (float)."""
    pending = total_course_fee - amount_paid
    return f"Pending Fee Amount: ₹{pending:.2f}"

@tool
def library_fine_calculator(delayed_days: int) -> str:
    """Calculates library fine. Rule: Fine = ₹5 × Delayed Days.
    Inputs: delayed_days (int)."""
    fine = delayed_days * 5
    return f"Fine Amount: ₹{fine}"

@tool
def hostel_fee_calculator(monthly_hostel_fee: float, months_stayed: int) -> str:
    """Calculates total hostel fee.
    Inputs: monthly_hostel_fee (float), months_stayed (int)."""
    total_fee = monthly_hostel_fee * months_stayed
    return f"Total Hostel Fee: ₹{total_fee:.2f}"

if __name__ == "__main__":
    llm = ChatOllama(model="qwen2.5-coder:7b", temperature=0)
    tools = [
        attendance_calculator,
        result_calculator,
        fee_balance_calculator,
        library_fine_calculator,
        hostel_fee_calculator
    ]

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an AI College Assistant. Answer the user queries using the provided tools strictly."),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])

    agent = create_tool_calling_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    queries = [
        "I attended 72 classes out of 90. Am I eligible for exams?",
        "My marks are 95, 90, 88, 91 and 87. What is my grade?",
        "My course fee is 50000 and I have paid 35000. How much fee is pending?",
        "I returned a library book 8 days late. What is the fine amount?",
        "Hostel fee is 6000 per month and I stayed for 5 months. Calculate my hostel fee.",
        "Multi-Tool Challenge:\nI attended 80 classes out of 100.\nMy marks are 90, 85, 88, 92 and 95.\nMy course fee is 60000 and I paid 45000.\n\nProvide:\n1. Attendance Status\n2. Grade\n3. Pending Fee"
    ]

    for i, query in enumerate(queries, 1):
        print(f"\n--- Running Test Case {i} ---")
        print(f"Query: {query}\n")
        response = agent_executor.invoke({"input": query})
        print(f"\nFinal Answer:\n{response['output']}\n")
        print("-" * 50)