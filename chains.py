"""LangChain RAG chain construction for conversational AI."""

from typing import Any
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_core.runnables import Runnable
from langchain_groq import ChatGroq
from vectorstore import get_vectorstore

from config import (
    GROQ_MODEL_NAME,
    GROQ_MODEL_TEMPERATURE,
)
from memory import get_session_history
from vectorstore import get_vectorstore
from prompts import contextualize_prompt, qa_prompt


def get_rag_chain() -> Runnable:
    """Create a RAG chain combining document retrieval with LLM generation."""
    llm = ChatGroq(
        model=GROQ_MODEL_NAME,
        temperature=float(GROQ_MODEL_TEMPERATURE),
    )

    retriever = get_vectorstore().as_retriever()
    

    history_aware_retriever = create_history_aware_retriever(
        llm=llm,
        retriever=retriever,
        prompt=contextualize_prompt
    )

    question_answer_chain = create_stuff_documents_chain(
        llm=llm,
        prompt=qa_prompt,
    )

    return create_retrieval_chain(history_aware_retriever, question_answer_chain)


def get_conversational_rag_chain() -> RunnableWithMessageHistory:
    """Create a RAG chain with persistent conversation history."""
    rag_chain = get_rag_chain()

    return RunnableWithMessageHistory(
        runnable=rag_chain,
        get_session_history=get_session_history,
        input_messages_key='input',
        history_messages_key='chat_history',
        output_messages_key='answer',
    )
