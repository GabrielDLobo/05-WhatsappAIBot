"""Vector store management for RAG knowledge base using Chroma."""

import os
import shutil
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

from config import (
    EMBEDDING_PROVIDER,
    HUGGINGFACE_EMBEDDING_MODEL,
    RAG_FILES_DIR,
    VECTOR_STORE_PATH,
)


def _extract_doc_metadata(file_path: str) -> dict:
    """Extract simple metadata from file naming conventions for legal retrieval."""
    base_name = Path(file_path).stem.lower()
    theme = 'geral'
    if 'ferias' in base_name:
        theme = 'ferias'
    elif 'rescisao' in base_name:
        theme = 'rescisao'
    elif 'jornada' in base_name or 'hora' in base_name:
        theme = 'jornada'

    return {
        'fonte': 'base_local_rag',
        'tema': theme,
        'arquivo': Path(file_path).name,
    }


def _get_embeddings():
    """Get embedding provider configured via environment variable."""
    if EMBEDDING_PROVIDER == 'openai':
        return OpenAIEmbeddings()

    return HuggingFaceEmbeddings(model_name=HUGGINGFACE_EMBEDDING_MODEL)


def load_documents():
    """Load and process documents from RAG files directory."""
    docs = []
    processed_dir = os.path.join(RAG_FILES_DIR, 'processed')
    os.makedirs(processed_dir, exist_ok=True)

    files = [
        os.path.join(RAG_FILES_DIR, f)
        for f in os.listdir(RAG_FILES_DIR)
        if f.endswith('.pdf') or f.endswith('.txt')
    ]

    for file in files:
        loader = PyPDFLoader(file) if file.endswith('.pdf') else TextLoader(file)
        loaded_docs = loader.load()
        metadata = _extract_doc_metadata(file)
        for doc in loaded_docs:
            doc.metadata.update(metadata)
        docs.extend(loaded_docs)
        dest_path = os.path.join(processed_dir, os.path.basename(file))
        shutil.move(file, dest_path)

    return docs

def get_vectorstore():
    """Get or create Chroma vector store for document retrieval."""
    embeddings = _get_embeddings()
    docs = load_documents()
    if docs:
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
        )
        splits = text_splitter.split_documents(docs)
        return Chroma.from_documents(
            documents=splits,
            embedding=embeddings,
            persist_directory=VECTOR_STORE_PATH,
        )
    return Chroma(
        embedding_function=embeddings,
        persist_directory=VECTOR_STORE_PATH,
    )
