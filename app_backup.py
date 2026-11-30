
import streamlit as st
from pathlib import Path

from src.rag_chain import ask_question
from src.retriever import search_documents
from src.pdf_processor import process_pdf
from src.vector_store import create_vector_store

st.set_page_config(
    page_title="AI PDF Chatbot",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI-Powered PDF Chatbot")
st.caption("Upload a PDF and ask questions using AI.")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdf_ready" not in st.session_state:
    st.session_state.pdf_ready = False

# Sidebar
with st.sidebar:
    st.header("📂 Upload PDF")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if uploaded_file is not None:
        if st.button("Process PDF", use_container_width=True):
            with st.spinner("Processing your PDF..."):
                try:
                    data_folder = Path("data")
                    data_folder.mkdir(exist_ok=True)

                    pdf_path = data_folder / "uploaded_document.pdf"
                    pdf_path.write_bytes(uploaded_file.getvalue())

                    # Extract text and split into chunks
                    chunks = process_pdf(str(pdf_path))

                    # Create embeddings and FAISS index
                    create_vector_store(chunks)

                    st.session_state.pdf_ready = True
                    st.session_state.messages = []

                    st.success("PDF processed successfully!")

                except Exception as e:
                    st.error(f"Error processing PDF: {e}")

    st.divider()
    st.subheader("Project Information")
    st.write("**Model:** Llama 3.2 (3B)")
    st.write("**Vector Database:** FAISS")
    st.write("**Embeddings:** Hugging Face")
    st.write("**PDF Processing:** OCR + PyMuPDF")

    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []

# Main chat area
if st.session_state.pdf_ready:
    st.success("Your PDF is ready. Ask your questions below!")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
question = st.chat_input("Ask a question about your PDF...")

if question:
    if not st.session_state.pdf_ready:
        st.warning("Please upload and process a PDF first.")
    else:
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Searching PDF and generating answer..."):
                answer = ask_question(question)
                documents = search_documents(question, k=3)

            st.markdown(answer)

            with st.expander("View PDF sources"):
                for i, doc in enumerate(documents):
                    st.write(
                        f"Source {i + 1} — Page "
                        f"{doc.metadata.get('page', 'Unknown')}"
                    )
                    st.write(doc.page_content[:500])

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })
