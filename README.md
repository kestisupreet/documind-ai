
# DocuMind AI – AI-Powered PDF Chatbot

## Project Overview

DocuMind AI is an AI-powered PDF question-answering application built using Retrieval-Augmented Generation (RAG).

Users can upload multiple PDF documents and ask questions. The application retrieves relevant information from the documents and generates contextual answers using a locally running LLM.

## Features

- Upload and process multiple PDF documents
- Extract text from scanned PDFs using OCR
- Split documents into searchable text chunks
- Generate embeddings using Hugging Face
- Store and retrieve vectors using FAISS
- Generate answers using Llama 3.2
- Conversational memory for follow-up questions
- Display PDF filenames and page references
- Download chat history
- Professional Streamlit interface

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| LLM | Llama 3.2 (3B) |
| LLM Runtime | Ollama |
| Embeddings | Hugging Face |
| Vector Database | FAISS |
| PDF Processing | PyMuPDF |
| OCR | Tesseract |
| Framework | LangChain |

## Project Architecture

1. User uploads PDF documents.
2. PyMuPDF and Tesseract extract document text.
3. LangChain splits text into chunks.
4. Hugging Face generates embeddings.
5. FAISS stores document vectors.
6. User submits a question.
7. Retriever finds relevant chunks.
8. Llama 3.2 generates an answer using retrieved context.
9. Application displays the answer and source references.

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-pdf-chatbot
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Tesseract OCR

On macOS:

```bash
brew install tesseract
```

### 5. Install Ollama

Download Ollama from:

https://ollama.com/download

### 6. Download the model

```bash
ollama pull llama3.2:3b
```

### 7. Run the application

```bash
streamlit run app.py
```

## Project Structure

```text
ai-pdf-chatbot/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── src/
│   ├── __init__.py
│   ├── pdf_processor.py
│   ├── ocr_processor.py
│   ├── vector_store.py
│   ├── retriever.py
│   └── rag_chain.py
│
├── data/
└── faiss_index/
```

## Future Improvements

- Persistent multi-document storage
- Improved retrieval using reranking
- Streaming AI responses
- User authentication
- Cloud deployment
- Document-level access management

## Author

2026 Computer Science Graduate

Interested in Artificial Intelligence, Data Science, and Generative AI.
