
from src.retriever import search_documents

question = "What are ACID properties in SQL?"

results = search_documents(question)

print("\nQuestion:", question)
print("\nRelevant information from PDF:\n")

for i, doc in enumerate(results):
    print(f"\n--- Result {i+1} ---")
    print("Page:", doc.metadata.get("page", "Unknown"))
    print(doc.page_content)
