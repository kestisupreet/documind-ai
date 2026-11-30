
from pathlib import Path
from src.pdf_processor import process_pdf

# Find PDF files inside the data folder
pdf_files = list(Path("data").glob("*.pdf"))

if not pdf_files:
    raise FileNotFoundError("No PDF file found inside the data folder.")

pdf_path = str(pdf_files[0])

print("Using PDF:", pdf_path)

chunks = process_pdf(pdf_path)

print("\nPDF processed successfully!")
print("Total chunks:", len(chunks))

for i, chunk in enumerate(chunks[:3]):
    print(f"\n--- Chunk {i+1} ---")
    print("Page:", chunk.metadata.get("page", "Unknown"))
    print(chunk.page_content[:300])
