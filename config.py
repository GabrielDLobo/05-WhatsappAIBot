"""Configuration management for WhatsApp AI Bot environment variables."""

import os
from typing import Optional

from dotenv import load_dotenv


load_dotenv()

# AI/LLM Configuration (Groq)
GROQ_API_KEY: Optional[str] = os.getenv('GROQ_API_KEY')
GROQ_MODEL_NAME: Optional[str] = os.getenv('GROQ_MODEL_NAME')
GROQ_MODEL_TEMPERATURE: Optional[str] = os.getenv('GROQ_MODEL_TEMPERATURE')

# AI Prompts Configuration
AI_CONTEXTUALIZE_PROMPT: Optional[str] = os.getenv('AI_CONTEXTUALIZE_PROMPT')
AI_SYSTEM_PROMPT: Optional[str] = os.getenv('AI_SYSTEM_PROMPT')

# RAG (Retrieval-Augmented Generation) Configuration
VECTOR_STORE_PATH: Optional[str] = os.getenv('VECTOR_STORE_PATH')
RAG_FILES_DIR: Optional[str] = os.getenv('RAG_FILES_DIR')

# Evolution API Configuration (WhatsApp Integration)
EVOLUTION_API_URL: Optional[str] = os.getenv('EVOLUTION_API_URL')
EVOLUTION_INSTANCE_NAME: Optional[str] = os.getenv('EVOLUTION_INSTANCE_NAME')
EVOLUTION_AUTHENTICATION_API_KEY: Optional[str] = os.getenv('AUTHENTICATION_API_KEY')

# Message Processing and Caching Configuration
REDIS_URL: Optional[str] = os.getenv('CACHE_REDIS_URI')
BUFFER_KEY_SUFIX: Optional[str] = os.getenv('BUFFER_KEY_SUFIX')
DEBOUNCE_SECONDS: Optional[str] = os.getenv('DEBOUNCE_SECONDS')
BUFFER_TTL: Optional[str] = os.getenv('BUFFER_TTL')
