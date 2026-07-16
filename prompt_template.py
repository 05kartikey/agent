from langchain_core.prompts import ChatPromptTemplate
prompt=ChatPromptTemplate.from_template("What is a {topic}?")
print(prompt.format(topic="cat"))