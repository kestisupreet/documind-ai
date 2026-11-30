
from src.pdf_processor import extract_pdf_text

pdf_path = "/Users/supreetkesti/ai-pdf-chatbot/data/Data_Analyst_SQL_Theory_Interview_QA.pdf"

documents = extract_pdf_text(pdf_path)

total_chars = sum(len(doc.page_content) for doc in documents)

print("Total pages:", len(documents))
print("Total extracted characters:", total_chars)

for i, doc in enumerate(documents[:10]):
    print(f"\nPage {i + 1}")
    print("Characters:", len(doc.page_content))
    print("Extracted text:", repr(doc.page_content[:200]))
