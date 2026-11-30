
from langchain_ollama import ChatOllama
from src.retriever import search_documents


def ask_question(
    question,
    chat_history=None,
    workspace_id="default",
    source_filter=None
):

    if chat_history is None:
        chat_history = []

    # Retrieve relevant PDF content
    documents = search_documents(
        question,
        k=4,
        workspace_id=workspace_id,
        source_filter=source_filter
    )

    if not documents:
        return "No relevant information was found in the selected PDFs."

    # Prepare context with source references
    context_parts = []

    for doc in documents:

        source = doc.metadata.get("source", "Unknown PDF")
        page = doc.metadata.get("page", "Unknown")

        context_parts.append(
            f"""
[Source: {source}, Page: {page}]
{doc.page_content}
"""
        )

    context = "\n\n".join(context_parts)

    # Prepare conversation history
    history_text = ""

    for message in chat_history[-6:]:

        history_text += (
            f"{message['role'].upper()}: "
            f"{message['content']}\n"
        )

    # Initialize local LLM
    llm = ChatOllama(
        model="llama3.2:3b",
        temperature=0
    )

    prompt = f"""
You are an intelligent PDF question-answering assistant.

Use the conversation history to understand follow-up questions.

Answer using only the provided PDF context.

Rules:
1. Do not use outside knowledge to answer.
2. If the context does not contain the answer, say:
   "The requested information is not available in the selected documents."
3. Do not guess, assume, or invent facts.
4. If multiple sources provide information, combine them carefully.
5. Mention the source filename and page number for important facts.
6. If the question is unrelated to the PDFs, explain that it is outside the available document context.

Include source filename and page number for important facts.

CONVERSATION HISTORY:
{history_text}

PDF CONTEXT:
{context}

CURRENT QUESTION:
{question}

ANSWER:
"""

    response = llm.invoke(prompt)

    return response.content
