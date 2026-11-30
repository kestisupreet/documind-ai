
from pathlib import Path
from src.pdf_processor import process_pdf
from src.vector_store import create_vector_store

pdf_files = list(Path("data").glob("*.pdf"))

if not pdf_files:
    raise FileNotFoundError("No PDF found in data folder.")

pdf_path = str(pdf_files[0])

print("Processing PDF...")

chunks = process_pdf(pdf_path)

print("Total chunks:", len(chunks))

print("\nCreating embeddings and FAISS vector database...")

vector_store = create_vector_store(chunks)

print("\nFAISS vector database created successfully!")
