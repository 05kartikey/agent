import ollama

chat_history = []

while True:
    user_input = input("Enter a message (or 'exit' to quit): ").strip()
    if user_input.lower() == 'exit':
        break
    if user_input.lower() == 'history':
        for i,msg in enumerate(chat_history):
            role = "User" if msg['role'] == 'user' else "Assistant"
            print(f"{i+1}: {role}: {msg['content']}")
        print()
        continue
    if not user_input:
        continue
    chat_history.append({
        'role':'user',
        'content': user_input
    })
    response = ollama.chat(model="qwen2.5-coder:7b", messages=chat_history)
    print("Response:", response.message.content)
    print()
    chat_history.append({
        'role':'assistant',
        'content': response.message.content
    })
    print(f"Chat history length: {len(chat_history)}")