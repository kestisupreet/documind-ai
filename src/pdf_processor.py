
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.ocr_processor import extract_scanned_pdf

def process_pdf(pdf_path):
    documents = extract_scanned_pdf(pdf_path)

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = text_splitter.split_documents(documents)

    return chunks
