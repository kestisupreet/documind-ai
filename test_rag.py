
from src.rag_chain import ask_question

question = "What are ACID properties in SQL?"

answer = ask_question(question)

print("\nQuestion:", question)
print("\nChatbot Answer:\n")
print(answer)
