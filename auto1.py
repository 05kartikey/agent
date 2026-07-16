from autogen import ConversableAgent

teacher=ConversableAgent(name="Teacher", llm_config=False,human_input_mode="NEVER")
student=ConversableAgent(name="Student", llm_config=False,human_input_mode="NEVER")

teacher.send("What is the capital of France?", recipient=student,request_reply=False)
student.send("The capital of France is Paris.", recipient=teacher,request_reply=False)


print("Teacher's messages:")
for msg in teacher.chat_messages.get(student,[]):
    print(f"[{msg['role'].upper()}] {msg['content']}")

print("\nStudent's messages:")
for msg in student.chat_messages.get(teacher,[]):
    print(f"[{msg['role'].upper()}] {msg['content']}")

teacher2=ConversableAgent(name="Teacher", llm_config=False,human_input_mode="NEVER")
student1=ConversableAgent(name="Student1", llm_config=False,human_input_mode="NEVER")
student2=ConversableAgent(name="Student2", llm_config=False,human_input_mode="NEVER")

question = "What is the difference between AI and Machine Learning?"
 
teacher2.send(message=question, recipient=student1, request_reply=False)
teacher2.send(message=question, recipient=student2, request_reply=False)

student1.send(
    message="AI is the broad concept of machines being smart. ML is a subset where machines learn from data.",
    recipient=teacher2, request_reply=False
)
student2.send(
    message="AI makes machines intelligent. ML lets machines improve through experience without being explicitly programmed.",
    recipient=teacher2, request_reply=False
)

print(f"Teacher asked: {question}")
print("\nAnswers received by Teacher:")
for partner in [student1, student2]:
    for msg in teacher2.chat_messages.get(partner, []):
        if msg["role"] == "user":
            print(f"  {partner.name}: {msg['content']}")