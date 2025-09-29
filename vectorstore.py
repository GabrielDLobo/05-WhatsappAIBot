"""Vector store management for RAG knowledge base using Chroma."""

import os
import shutil
from typing import List, Optional
import logging

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

from config import RAG_FILES_DIR, VECTOR_STORE_PATH

logger = logging.getLogger(__name__)


def load_documents() -> List[Document]:
    """Load and process documents from RAG files directory."""
    docs = []

    processed_dir = os.path.join(RAG_FILES_DIR, 'processed')
    os.makedirs(processed_dir, exist_ok=True)

    files = [
        os.path.join(RAG_FILES_DIR, f)
        for f in os.listdir(RAG_FILES_DIR)
        if f.endswith('.pdf') or f.endswith('.txt')
    ]

    logger.info(f"Found {len(files)} documents to process")

    for file in files:
        try:
            if file.endswith('.pdf'):
                loader = PyPDFLoader(file)
            else:
                loader = TextLoader(file)

            file_docs = loader.load()
            docs.extend(file_docs)

            dest_path = os.path.join(processed_dir, os.path.basename(file))
            shutil.move(file, dest_path)

            logger.info(f"Processed and moved: {os.path.basename(file)}")

        except Exception as e:
            logger.error(f"Error processing file {file}: {str(e)}")
            continue

    logger.info(f"Successfully loaded {len(docs)} document chunks")
    return docs


def get_vectorstore() -> Chroma:
    """Get or create Chroma vector store for document retrieval."""
    docs = load_documents()

    if docs:
        logger.info(f"Processing {len(docs)} new documents for vector store")

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
        )

        splits = text_splitter.split_documents(docs)
        logger.info(f"Created {len(splits)} text chunks from documents")

        vectorstore = Chroma.from_documents(
            documents=splits,
            embedding=HuggingFaceEmbeddings(),
            persist_directory=VECTOR_STORE_PATH,
        )

        logger.info("Vector store created with new documents")
        return vectorstore

    else:
        logger.info("Loading existing vector store")
        vectorstore = Chroma(
            embedding_function=HuggingFaceEmbeddings(),
            persist_directory=VECTOR_STORE_PATH,
        )

        return vectorstore
