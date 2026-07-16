from langchain_core.messages import HumanMessage
from extractor_profile  import extractor_profile

test_state={"message":[HumanMessage(content="My name is John Doe, my registration number is 123456, I am from the Computer Science department, and I have a query regarding course registration.")], "student_name": None, "reg_no": None, "dept": None, "query_category": "", "kb_context": ""}

result=extractor_profile(test_state)
print(result)