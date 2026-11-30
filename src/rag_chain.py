
from langchain_ollama import ChatOllama
from src.retriever import search_documents


def ask_question(question, chat_history=None):

    if chat_history is None:
        chat_history = []

    # Retrieve relevant PDF content
    documents = search_documents(question, k=4)

    if not documents:
        return "No relevant information was found in your PDFs."

    # Prepare PDF context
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

    # Load local LLM
    llm = ChatOllama(
        model="llama3.2:3b",
        temperature=0
    )

    prompt = f"""
You are an intelligent PDF question-answering assistant.

Use the conversation history to understand follow-up questions.
Answer factual questions using only the provided PDF context.
Do not invent information.
If the answer is missing, clearly say it is not available.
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
