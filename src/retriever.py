
from langchain_community.vectorstores import FAISS

from src.vector_store import get_embeddings
from src.storage import get_index_path


def load_vector_store(workspace_id="default"):

    index_path = get_index_path(workspace_id)

    if not (index_path / "index.faiss").exists():
        raise FileNotFoundError(
            f"No FAISS index found for workspace: {workspace_id}"
        )

    embeddings = get_embeddings()

    vector_store = FAISS.load_local(
        str(index_path),
        embeddings,
        allow_dangerous_deserialization=True
    )

    return vector_store


def search_documents(
    question,
    k=3,
    workspace_id="default",
    source_filter=None
):

    vector_store = load_vector_store(workspace_id)

    search_filter = None

    if source_filter:
        search_filter = {"source": source_filter}

    results = vector_store.similarity_search(
        question,
        k=k,
        filter=search_filter
    )

    return results
