
import streamlit as st
from pathlib import Path

from src.rag_chain import ask_question
from src.retriever import search_documents
from src.pdf_processor import process_pdf
from src.vector_store import create_vector_store

st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
.stApp {
    background-color: #101827;
    color: #F8FAFC;
}

[data-testid="stSidebar"] {
    background-color: #172235;
}

.main-title {
    font-size: 38px;
    font-weight: 700;
    color: #60A5FA;
}

.subtitle {
    color: #94A3B8;
    font-size: 16px;
}

div[data-testid="stChatMessage"] {
    background-color: #1E293B;
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 12px;
}

.stButton button {
    border-radius: 8px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdf_ready" not in st.session_state:
    st.session_state.pdf_ready = False

if "uploaded_names" not in st.session_state:
    st.session_state.uploaded_names = []

# Sidebar
with st.sidebar:
    st.markdown("## 📚 DocuMind AI")
    st.caption("Your intelligent PDF assistant")

    st.divider()

    st.markdown("### Upload Documents")

    uploaded_files = st.file_uploader(
        "Select PDF documents",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button("⚡ Process Documents", use_container_width=True):
        if not uploaded_files:
            st.warning("Upload at least one PDF.")
        else:
            all_chunks = []
            processed_names = []

            with st.spinner("Processing documents..."):
                try:
                    data_folder = Path("data/uploads")
                    data_folder.mkdir(parents=True, exist_ok=True)

                    for uploaded_file in uploaded_files:
                        filename = Path(uploaded_file.name).name
                        pdf_path = data_folder / filename

                        pdf_path.write_bytes(uploaded_file.getvalue())

                        chunks = process_pdf(str(pdf_path))

                        for chunk in chunks:
                            chunk.metadata["source"] = filename

                        all_chunks.extend(chunks)
                        processed_names.append(filename)

                    if not all_chunks:
                        raise ValueError("No readable text found in the PDFs.")

                    create_vector_store(all_chunks)

                    st.session_state.pdf_ready = True
                    st.session_state.uploaded_names = processed_names
                    st.session_state.messages = []

                    st.success("Documents processed successfully!")
                    st.rerun()

                except Exception as e:
                    st.error(f"Processing failed: {e}")

    st.divider()

    st.markdown("### 📂 Your Documents")

    if st.session_state.pdf_ready:
        for name in st.session_state.uploaded_names:
            st.markdown(f"📄 {name}")
    else:
        st.caption("No documents uploaded yet.")

    st.divider()

    st.markdown("### ⚙️ AI Configuration")
    st.caption("Model: Llama 3.2 (3B)")
    st.caption("Embeddings: Hugging Face")
    st.caption("Vector Store: FAISS")
    st.caption("PDF Processing: OCR")

    # Download chat history
if st.session_state.messages:
    chat_text = ""

    for message in st.session_state.messages:
        role = message["role"].upper()
        content = message["content"]

        chat_text += f"\n{role}:\n{content}\n"
        chat_text += "-" * 50 + "\n"

    st.download_button(
        label="📥 Download Chat History",
        data=chat_text,
        file_name="documind_chat_history.txt",
        mime="text/plain",
        use_container_width=True
    )

if st.button("🗑️ Clear Chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

# Main page
st.markdown(
    '<div class="main-title">DocuMind AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Chat with your PDF documents using local AI.</div>',
    unsafe_allow_html=True
)

st.divider()

if st.session_state.pdf_ready:
    st.success(
        f"Ready to answer questions from "
        f"{len(st.session_state.uploaded_names)} document(s)."
    )
else:
    st.info("Upload and process PDFs from the sidebar to get started.")

# Chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
question = st.chat_input("Ask anything about your documents...")

if question:
    if not st.session_state.pdf_ready:
        st.warning("Please upload and process your PDFs first.")
    else:
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking and searching your documents..."):
                chat_history = st.session_state.messages[:-1]
                answer = ask_question(question, chat_history)
                documents = search_documents(question, k=4)

            st.markdown(answer)

            with st.expander("📖 View Sources"):
                for i, doc in enumerate(documents):
                    st.markdown(
                        f"**Source {i+1}:** "
                        f"{doc.metadata.get('source', 'Unknown')}"
                    )
                    st.caption(
                        f"Page {doc.metadata.get('page', 'Unknown')}"
                    )
                    st.write(doc.page_content[:500])

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })
