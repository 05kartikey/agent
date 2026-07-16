from langchain_ollama import ChatOllama
from langchain.tools import tool
from langchain_classic.agents import create_tool_calling_agent
from langchain_classic.agents import AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
 
@tool
def attendance_tool(total_classes:int,attended_classes:int)->str:
    """Calculate the attendance percentage of a student"""
    percentage = (attended_classes/total_classes)*100
    return f"The attendance percentage is {percentage:.2f}%"
 
@tool
def marks_tool(mark1:int,mark2:int,mark3:int)->str:
    """Calculate the average marks of a student"""
    total= mark1+mark2+mark3
    average = total/3
    return f"Total Marks: {total}, The average marks is {average:.2f}"
 
@tool
def cgpa_tool(grade1: float, grade2: float, grade3: float) -> str:
    """Calculates CGPA based on 3 subject grade points."""
    cgpa = (grade1 + grade2 + grade3 ) / 3
    return f"CGPA: {cgpa:.2f}"
 
#LLM Initialization
llm = ChatOllama(model="qwen3:8b", temperature=0)
 
tools = [attendance_tool, marks_tool, cgpa_tool]
 
prompt = ChatPromptTemplate.from_messages( [ ( "system",
                                              """You are a Student Assistant. Use the available tools whenever required. Always provide clear answers.""" ),
                                            ("human", "{input}"), ("placeholder", "{agent_scratchpad}") ] )
 
#Tool Calling Agent Creation
agent = create_tool_calling_agent( llm=llm, tools=tools, prompt=prompt )
 
agent_executor = AgentExecutor( agent=agent, tools=tools, verbose=True )
 
response = agent_executor.invoke( { "input": "I attended 47 classes out of 81. What is my attendance percentage?" } )
print("\nFinal Answer:")
print(response["output"])