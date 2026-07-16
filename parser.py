from langchain_ollama import ChatOllama
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import PromptTemplate
 
llm = ChatOllama(model="qwen2.5-coder:7b",temperature=1)  # Initialize the language model with specified parameters
parser = JsonOutputParser()
prompt = PromptTemplate(
    template="""
Generate details of a student.
{format_instructions}
""",
    input_variables=[],
    partial_variables={
        "format_instructions": parser.get_format_instructions()
    }
)
 
chain = prompt | llm | parser
print(chain.invoke({}))