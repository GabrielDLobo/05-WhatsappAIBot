"""LangChain RAG chain construction for conversational AI."""

from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq

from config import (
    LLM_PROVIDER,
    GROQ_MODEL_NAME,
    GROQ_MODEL_TEMPERATURE,
    OPENAI_MODEL_NAME,
    OPENAI_MODEL_TEMPERATURE,
)
from memory import get_session_history
from vectorstore import get_vectorstore
from prompts import contextualize_prompt, qa_prompt


def _get_chat_model():
    """Build the configured chat model provider."""
    if LLM_PROVIDER == 'groq':
        return ChatGroq(
            model=GROQ_MODEL_NAME,
            temperature=GROQ_MODEL_TEMPERATURE,
        )

    return ChatOpenAI(
        model=OPENAI_MODEL_NAME,
        temperature=OPENAI_MODEL_TEMPERATURE,
    )


def get_rag_chain():
    """Create a RAG chain combining document retrieval with LLM generation."""
    llm = _get_chat_model()
    retriever = get_vectorstore().as_retriever(search_kwargs={'k': 5})
    history_aware_retriever = create_history_aware_retriever(llm, retriever, contextualize_prompt)
    question_answer_chain = create_stuff_documents_chain(
        llm=llm,
        prompt=qa_prompt,
    )
    return create_retrieval_chain(history_aware_retriever, question_answer_chain)

def get_conversational_rag_chain():
    rag_chain = get_rag_chain()
    return RunnableWithMessageHistory(
        runnable=rag_chain,
        get_session_history=get_session_history,
        input_messages_key='input',
        history_messages_key='chat_history',
        output_messages_key='answer',
    )
