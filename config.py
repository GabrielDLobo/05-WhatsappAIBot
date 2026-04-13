"""Configuration management for WhatsApp AI Bot environment variables."""

import os

from dotenv import load_dotenv


load_dotenv()


def _to_float(value: str, default: float) -> float:
	"""Convert env var to float with fallback."""
	try:
		return float(value)
	except (TypeError, ValueError):
		return default


def _to_int(value: str, default: int) -> int:
	"""Convert env var to int with fallback."""
	try:
		return int(value)
	except (TypeError, ValueError):
		return default


# AI / LLM configuration
LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'openai').lower()

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
OPENAI_MODEL_NAME = os.getenv('OPENAI_MODEL_NAME', 'gpt-4o-mini')
OPENAI_MODEL_TEMPERATURE = _to_float(os.getenv('OPENAI_MODEL_TEMPERATURE'), 0.0)

GROQ_API_KEY = os.getenv('GROQ_API_KEY')
GROQ_MODEL_NAME = os.getenv('GROQ_MODEL_NAME', 'openai/gpt-oss-120b')
GROQ_MODEL_TEMPERATURE = _to_float(os.getenv('GROQ_MODEL_TEMPERATURE'), 0.0)

# Embeddings configuration (used by vector store)
EMBEDDING_PROVIDER = os.getenv('EMBEDDING_PROVIDER', 'huggingface').lower()
HUGGINGFACE_EMBEDDING_MODEL = os.getenv(
	'HUGGINGFACE_EMBEDDING_MODEL',
	'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2',
)

# AI prompts configuration
AI_CONTEXTUALIZE_PROMPT = os.getenv(
	'AI_CONTEXTUALIZE_PROMPT',
	(
		'Dado o historico da conversa e a ultima pergunta do usuario, reformule em uma '
		'pergunta independente sem responder.'
	),
)
AI_SYSTEM_PROMPT = os.getenv(
	'AI_SYSTEM_PROMPT',
	(
		'Voce e um agente de triagem trabalhista focado em CLT para respostas informativas. '
		'Use somente o contexto recuperado para responder. Nao invente leis, artigos, '
		'incisos, sumulas ou jurisprudencia. Se houver ambiguidade, faca ate 2 perguntas '
		'curtas de clarificacao antes da orientacao final. Sempre que houver base, cite os '
		'artigos/incisos identificados no contexto. Se nao houver base suficiente, diga '
		'explicitamente que nao encontrou fundamento na base disponivel e recomende consulta '
		'com advogado trabalhista ou sindicato. Nunca se apresente como advogado e nao '
		'redija peticoes, defesas ou estrategia processual. Contexto recuperado:\n{context}'
	),
)

# RAG configuration
VECTOR_STORE_PATH = os.getenv('VECTOR_STORE_PATH', 'vectorstore')
RAG_FILES_DIR = os.getenv('RAG_FILES_DIR', 'rag_files')

# Evolution API configuration (WhatsApp integration)
EVOLUTION_API_URL = os.getenv('EVOLUTION_API_URL')
EVOLUTION_INSTANCE_NAME = os.getenv('EVOLUTION_INSTANCE_NAME')
EVOLUTION_AUTHENTICATION_API_KEY = os.getenv('AUTHENTICATION_API_KEY')

# Message processing and caching configuration
REDIS_URL = os.getenv('CACHE_REDIS_URI', 'redis://redis:6379/6')
BUFFER_KEY_SUFIX = os.getenv('BUFFER_KEY_SUFIX', '_msg_buffer')
DEBOUNCE_SECONDS = _to_float(os.getenv('DEBOUNCE_SECONDS'), 10.0)
BUFFER_TTL = _to_int(os.getenv('BUFFER_TTL'), 300)
