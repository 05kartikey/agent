from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel
from langchain_community.vectorstores import FAISS
from langchain_classic.agents import create_tool_calling_agent,AgentExecutor
from langchain_core.messages import HumanMessage,AIMessage
from datetime import datetime

llm = ChatOllama(model="qwen3:8b",temperature=0)
embeddings = OllamaEmbeddings(model="nomic-embed-text:latest")

vectorstore = FAISS.load_local("vectorstore", embeddings=embeddings,allow_dangerous_deserialization=True)
retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

chat_history=[]
@tool
def experience_calculator(start_year:int)->str:
    """Calculate the experience of a candidate"""
    return str(datetime.now().year-start_year)

@tool
def eligibility_checker(skills:str)->str:
    """Check if the candidate is eligible for the job based on their skills"""
    required_skills = {"python", "java", "sql","git","docker","kubernetes"}
    candidate={skill.strip().lower() for skill in skills.split(",")}
    missing_skills = required_skills - candidate
    if missing_skills:
        return f"The candidate is not eligible for the job. Missing skills: {', '.join(missing_skills)}"
    return "The candidate is eligible for the job."

@tool
def company_policy_search(question:str)->str:
    """search the company policy based on the question"""
    docs=retriever.invoke(question)

    context="\n".join([doc.page_content for doc in docs])
    prompt=f"""answer only based on the context provided below Context: {context} Question: {question}"""
    result=llm.invoke(prompt)
    return result.content
    
@tool
def interview_question_generator(skill:str)->str:
    """generate an interview question based on the skill"""
    prompt=f"""generate 5 interview question based on the skill: {skill}"""
    return llm.invoke(prompt).content

tools=[experience_calculator,eligibility_checker,company_policy_search,interview_question_generator]

prompt=ChatPromptTemplate.from_messages([("system",
                                        """
                                        You are an HR Recruitment Assistant.
                                        Available tools:
                                        - experience_calculator
                                        - eligibility_checker
                                        - company_policy_search
                                        - interview_question_generator
                                        Rules:
                                        1. If the question is about:
                                        - company policy
                                        - leave policy
                                        - notice period
                                        - working hours
                                        - holidays
                                        - job description
                                        ALWAYS use company_policy_search.
                                        2. After receiving a tool result:
                                        - Give the final answer to the user.
                                        - Do NOT return tool names.
                                        - Do NOT return JSON.
                                        - Do NOT return function arguments.
                                        3. Respond in plain English.
                                        Example:
                                        User: What is the leave policy?
                                        Action: company_policy_search("leave policy")
                                        Tool Result:
                                        Employees receive 20 annual leaves.
                                        Final Answer:
                                        The company provides 20 annual leaves per year.
                                        """),
                                        ("placeholder", "{chat_history}"),
                                        ("human","{input}"),
                                        ("placeholder", "{agent_scratchpad}")])

agent=create_tool_calling_agent(llm=llm,tools=tools,prompt=prompt)
agent_executor=AgentExecutor(agent=agent,tools=tools,verbose=True,handle_parsing_errors=True,handle_tool_errors=True)

class Candidate(BaseModel):
    name:str
    experience:int
    skills:str

structured_llm=llm.with_structured_output(Candidate)

while True:
    user_input=input("User: ")
    if user_input.lower() in ["exit","quit"]:
        break
    if user_input.lower().startswith("resume:"):
        resume=user_input[7:].strip()
        candidate=structured_llm.invoke(  f"""Extract: Name Experience Skills from Resume: {resume}""")
        print(candidate)
        continue
    response=agent_executor.invoke({
        "input":user_input,
        "chat_history":chat_history})
    chat_history.append(HumanMessage(content=user_input))
    chat_history.append(AIMessage(content=response['output']))
    print(f"HR Assistant: {response['output']}")