
import streamlit as st
from pathlib import Path
from src.chat_export import export_chat_to_pdf

from src.rag_chain import ask_question
from src.retriever import search_documents
from src.pdf_processor import process_pdf
from src.vector_store import (
    create_vector_store,
    rebuild_vector_store
)

from src.storage import delete_document
from src.storage import (
    get_workspace_path,
    get_documents,
    get_workspaces,
    register_document,
    validate_workspace_id
)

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

if "active_workspace" not in st.session_state:
    st.session_state.active_workspace = None


# Sidebar
with st.sidebar:

    st.markdown("## 📚 DocuMind AI")
    st.caption("Your intelligent PDF assistant")

    st.divider()

    # Workspace selection
    st.markdown("### 🗂️ Workspace")

    existing_workspaces = get_workspaces()

    workspace_input = st.text_input(
        "Workspace ID",
        value="my_documents",
        help="Use letters, numbers, hyphens or underscores."
    )

    try:
        workspace_id = validate_workspace_id(workspace_input)
        workspace_valid = True
    except ValueError as e:
        workspace_valid = False
        workspace_id = None
        st.error(str(e))

    if workspace_valid:

        if st.session_state.active_workspace != workspace_id:
            st.session_state.messages = []
            st.session_state.active_workspace = workspace_id

        workspace_path = get_workspace_path(workspace_id)

        st.caption(f"Active workspace: {workspace_id}")

        if workspace_id in existing_workspaces:
            st.success("Existing workspace selected")
        else:
            st.info("New workspace. Upload PDFs to get started.")

        # Load saved documents
        saved_documents = get_documents(workspace_id)

        uploaded_names = [
            filename
            for filename, file_path, uploaded_at in saved_documents
            if Path(file_path).exists()
        ]

        index_path = workspace_path / "faiss_index"

        pdf_ready = (
            (index_path / "index.faiss").exists()
            and (index_path / "index.pkl").exists()
        )

    else:
        pdf_ready = False
        uploaded_names = []

    st.divider()

    # Upload documents
    st.markdown("### Upload Documents")

    uploaded_files = st.file_uploader(
        "Select PDF documents",
        type=["pdf"],
        accept_multiple_files=True
    )

    if st.button("⚡ Process Documents", use_container_width=True):

        if not workspace_valid:
            st.error("Enter a valid workspace ID.")

        elif not uploaded_files:
            st.warning("Upload at least one PDF.")

        else:
            all_processed = True

            with st.spinner("Processing documents..."):

                try:
                    workspace_documents_path = (
                        workspace_path / "documents"
                    )
                    workspace_documents_path.mkdir(
                        parents=True,
                        exist_ok=True
                    )

                    existing_filenames = set(uploaded_names)
                    processed_count = 0

                    for uploaded_file in uploaded_files:

                        filename = Path(uploaded_file.name).name

                        if filename in existing_filenames:
                            st.warning(
                                f"{filename} already exists in this "
                                "workspace. Skipping duplicate."
                            )
                            continue

                        pdf_path = workspace_documents_path / filename

                        pdf_path.write_bytes(
                            uploaded_file.getvalue()
                        )

                        chunks = process_pdf(str(pdf_path))

                        for chunk in chunks:
                            chunk.metadata["source"] = filename

                        if not chunks:
                            raise ValueError(
                                f"No readable text found in {filename}."
                            )

                        # Add to this workspace's FAISS index
                        create_vector_store(
                            chunks,
                            workspace_id=workspace_id
                        )

                        # Save document information in SQLite
                        register_document(
                            workspace_id,
                            filename,
                            pdf_path
                        )

                        processed_count += 1
                        existing_filenames.add(filename)

                    st.success(
                        f"Successfully processed "
                        f"{processed_count} new document(s)!"
                    )

                    st.session_state.messages = []
                    st.rerun()

                except Exception as e:
                    st.error(f"Processing failed: {e}")

    st.divider()

    # Saved documents
    st.markdown("### 📂 Your Documents")
    st.markdown("### 📊 Workspace Overview")

total_documents = len(uploaded_names)

col1, col2 = st.columns(2)

with col1:
    st.metric("Total PDFs", total_documents)

with col2:
    st.metric("Workspace", workspace_id)
    # Document search filter
    st.markdown("### 🔎 Search Documents")

    document_options = ["All documents"] + uploaded_names

    selected_source = st.selectbox(
        "Search within",
        document_options,
        key=f"search_{workspace_id}"
    )

    source_filter = (
        None
        if selected_source == "All documents"
        else selected_source
    )
    if uploaded_names:
        for name in uploaded_names:
            st.markdown(f"📄 {name}")
    else:
        st.caption("No saved documents in this workspace.")

    # Delete document
    if uploaded_names:

        st.markdown("#### 🗑️ Manage Documents")

        selected_document = st.selectbox(
            "Select document to delete",
            uploaded_names,
            key=f"delete_{workspace_id}"
        )

        if st.button(
            "Delete Selected PDF",
            use_container_width=True
        ):

            try:
                with st.spinner("Updating document index..."):

                    # Get remaining documents
                    remaining_documents = [
                        doc for doc in saved_documents
                        if doc[0] != selected_document
                        and Path(doc[1]).exists()
                    ]

                    # Reprocess remaining PDFs
                    remaining_chunks = []

                    for filename, file_path, uploaded_at in remaining_documents:

                        chunks = process_pdf(file_path)

                        for chunk in chunks:
                            chunk.metadata["source"] = filename

                        remaining_chunks.extend(chunks)

                    # Rebuild FAISS index
                    rebuild_vector_store(
                        remaining_chunks,
                        workspace_id=workspace_id
                    )

                    # Remove selected PDF from SQLite and disk
                    deleted = delete_document(
                        workspace_id,
                        selected_document
                    )

                    if deleted:
                        st.session_state.messages = []
                        st.success(
                            f"{selected_document} deleted successfully!"
                        )
                        st.rerun()
                    else:
                        st.error("Document was not found.")

            except Exception as e:
                st.error(f"Deletion failed: {e}")

    st.divider()

    # AI configuration
    st.markdown("### ⚙️ AI Configuration")
    st.caption("Model: Llama 3.2 (3B)")
    st.caption("Embeddings: Hugging Face")
    st.caption("Vector Store: FAISS")
    st.caption("PDF Processing: OCR")


# Main page
st.markdown(
    '<div class="main-title">DocuMind AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Chat with your PDF documents using local AI.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

if not workspace_valid:
    st.warning("Enter a valid workspace ID in the sidebar.")

elif pdf_ready:
    st.success(
        f"Workspace '{workspace_id}' is ready. "
        f"{len(uploaded_names)} registered document(s)."
    )

else:
    st.info(
        "Upload and process PDFs from the sidebar to get started."
    )


# Download chat history

if st.session_state.messages:

    chat_text = ""

    for message in st.session_state.messages:
        role = message["role"].upper()
        content = message["content"]

        chat_text += f"\n{role}:\n{content}\n"
        chat_text += "-" * 50 + "\n"

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            label="📥 Download TXT",
            data=chat_text,
            file_name="documind_chat_history.txt",
            mime="text/plain",
            use_container_width=True
        )

    with col2:
        pdf_data = export_chat_to_pdf(
            st.session_state.messages
        )

        st.download_button(
            label="📄 Download PDF",
            data=pdf_data,
            file_name="documind_chat_history.pdf",
            mime="application/pdf",
            use_container_width=True
        )


# Clear chat
if st.button("🗑️ Clear Chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()


# Chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
question = st.chat_input("Ask anything about your documents...")

if question:

    if not workspace_valid:
        st.warning("Please enter a valid workspace ID.")

    elif not pdf_ready:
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

                answer = ask_question(
                    question,
                    chat_history,
                    workspace_id=workspace_id,
                    source_filter=source_filter
                )

                documents = search_documents(
                    question,
                    k=4,
                    workspace_id=workspace_id,
                    source_filter=source_filter
                )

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
