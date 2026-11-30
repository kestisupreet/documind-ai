
from src.ocr_processor import extract_scanned_pdf

pdf_path = "/Users/supreetkesti/ai-pdf-chatbot/data/Data_Analyst_SQL_Theory_Interview_QA.pdf"

documents = extract_scanned_pdf(pdf_path)

print("\nOCR completed!")

print("Total pages:", len(documents))

for i, doc in enumerate(documents[:5]):

    print(f"\n--- Page {i + 1} ---")

    print(doc.page_content[:500])
