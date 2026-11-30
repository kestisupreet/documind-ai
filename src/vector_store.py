
import shutil
import uuid

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from src.storage import get_index_path


def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )


def create_vector_store(chunks, workspace_id="default"):

    if not chunks:
        raise ValueError("No document chunks provided.")

    embeddings = get_embeddings()
    index_path = get_index_path(workspace_id)

    if (index_path / "index.faiss").exists():

        print("Adding documents to existing index...")

        vector_store = FAISS.load_local(
            str(index_path),
            embeddings,
            allow_dangerous_deserialization=True
        )

        vector_store.add_documents(chunks)

    else:

        print("Creating new FAISS index...")

        vector_store = FAISS.from_documents(
            documents=chunks,
            embedding=embeddings
        )

    vector_store.save_local(str(index_path))

    print(f"FAISS index saved: {index_path}")

    return vector_store


def rebuild_vector_store(chunks, workspace_id):

    index_path = get_index_path(workspace_id)
    parent_path = index_path.parent

    temp_path = parent_path / f"faiss_temp_{uuid.uuid4().hex}"
    backup_path = parent_path / f"faiss_backup_{uuid.uuid4().hex}"

    # Handle an empty workspace
    if not chunks:
        if index_path.exists():
            shutil.rmtree(index_path)

        print("No documents remaining. FAISS index removed.")
        return None

    try:
        print("Building new FAISS index...")

        embeddings = get_embeddings()

        vector_store = FAISS.from_documents(
            documents=chunks,
            embedding=embeddings
        )

        # Save the new index separately
        vector_store.save_local(str(temp_path))

        # Verify both required files exist
        if not (temp_path / "index.faiss").exists():
            raise RuntimeError("FAISS index file was not created.")

        if not (temp_path / "index.pkl").exists():
            raise RuntimeError("FAISS metadata file was not created.")

        # Move existing index to backup
        if index_path.exists():
            index_path.rename(backup_path)

        try:
            # Replace with the new index
            temp_path.rename(index_path)

        except Exception:
            if backup_path.exists():
                backup_path.rename(index_path)
            raise

        # Delete backup after successful replacement
        if backup_path.exists():
            shutil.rmtree(backup_path)

        print("FAISS index rebuilt successfully.")

        return vector_store

    except Exception:

        if temp_path.exists():
            shutil.rmtree(temp_path)

        # Restore the old index if replacement failed
        if backup_path.exists() and not index_path.exists():
            backup_path.rename(index_path)

        raise
