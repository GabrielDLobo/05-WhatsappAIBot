# Project Structure

This document provides a comprehensive overview of the project's directory structure and file organization.

## Root Directory Structure

```
05-WhatsappAIBot/
├── app.py                      # FastAPI webhook application
├── chains.py                   # LangChain RAG chain construction
├── config.py                   # Environment variable management
├── evolution_api.py            # EvolutionAPI client integration
├── memory.py                   # Conversation memory management
├── message_buffer.py           # Message buffering & debounce
├── prompts.py                  # AI prompt templates
├── vectorstore.py              # ChromaDB vector store management
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Bot container configuration
├── docker-compose.yml          # Multi-container orchestration
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
├── README.md                   # Project overview
│
├── docs/                       # Documentation directory
│   ├── index.md
│   ├── overview.md
│   ├── prerequisites.md
│   ├── installation.md
│   ├── configuration.md
│   ├── guidelines.md
│   ├── project-structure.md
│   ├── api-endpoints.md
│   ├── system-modeling.md
│   ├── authentication-security.md
│   ├── development.md
│   ├── testing.md
│   ├── deployment.md
│   ├── contributing.md
│   ├── project-images.md
│   └── release-notes.md
│
├── rag_files/                  # RAG knowledge base documents
│   └── processed/              # Processed documents archive
│
├── vectorstore/                # ChromaDB persistence directory
│
├── vectorstore_data/           # Docker volume mount for vector store
│
├── media/                      # Screenshots and images
│   ├── 1.png
│   ├── 2.png
│   └── 3.png
│
├── .claude/                    # Claude Code configuration
│
└── __pycache__/                # Python bytecode cache
```

## Core Application Files

### `app.py` - FastAPI Webhook Application

**Purpose**: Main application entry point that receives WhatsApp messages via webhook.

**Key Components:**
- FastAPI app initialization
- `/webhook` POST endpoint
- Message extraction logic
- Event filtering (MESSAGES_UPSERT only)
- Individual chat filtering (excludes groups)

**Dependencies:**
```python
from fastapi import FastAPI, Request
from message_buffer import buffer_message
```

**Flow:**
```
Webhook Request → Extract Message → Filter Event → Buffer Message → Return Response
```

---

### `chains.py` - LangChain RAG Chain Construction

**Purpose**: Builds the retrieval-augmented generation (RAG) pipeline combining LLM, retriever, and memory.

**Key Functions:**
- `_get_chat_model()`: Creates OpenAI or Groq LLM instance
- `get_rag_chain()`: Constructs retrieval chain with history-aware retriever
- `get_conversational_rag_chain()`: Wraps chain with conversation memory

**Architecture:**
```
LLM (OpenAI/Groq)
  ↓
History-Aware Retriever
  ↓
Document Retriever (ChromaDB, k=5)
  ↓
Question-Answer Chain
  ↓
Conversational Memory Wrapper
```

**Dependencies:**
```python
from langchain.chains import create_history_aware_retriever, create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.runnables.history import RunnableWithMessageHistory
```

---

### `config.py` - Configuration Management

**Purpose**: Centralized environment variable loading with type conversion and defaults.

**Key Variables:**
- LLM provider settings (OpenAI/Groq)
- Embedding provider settings (HuggingFace/OpenAI)
- EvolutionAPI connection settings
- Prompt configuration
- Redis and caching settings
- RAG paths and directories

**Type Conversion Helpers:**
```python
def _to_float(value: str, default: float) -> float
def _to_int(value: str, default: int) -> int
```

**Pattern:**
```python
LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'openai').lower()
OPENAI_MODEL_TEMPERATURE = _to_float(os.getenv('OPENAI_MODEL_TEMPERATURE'), 0.0)
```

---

### `evolution_api.py` - EvolutionAPI Client

**Purpose**: HTTP client for sending WhatsApp messages via EvolutionAPI.

**Key Functions:**
- `send_whatsapp_message(number: str, text: str)`: Sends text message to WhatsApp number

**API Endpoint:**
```
POST {EVOLUTION_API_URL}/message/sendText/{EVOLUTION_INSTANCE_NAME}
Headers: apikey={AUTHENTICATION_API_KEY}
```

**Error Handling:**
- Logs success/failure
- Returns `None` on request exceptions
- Handles unexpected HTTP status codes

---

### `memory.py` - Conversation Memory Management

**Purpose**: Manages persistent conversation history using Redis.

**Key Functions:**
- `get_session_history(session_id: str)`: Returns Redis-backed chat history for a session

**Implementation:**
```python
from langchain_community.chat_message_histories import RedisChatMessageHistory

def get_session_history(session_id: str) -> BaseChatMessageHistory:
    return RedisChatMessageHistory(
        session_id=session_id,
        url=REDIS_URL,
    )
```

**Storage:**
- Each chat session has a unique `session_id` (WhatsApp chat_id)
- History persists in Redis for conversation context
- Used by LangChain's `RunnableWithMessageHistory`

---

### `message_buffer.py` - Message Buffering System

**Purpose**: Aggregates rapid messages with debounce mechanism to provide comprehensive responses.

**Key Components:**
- `buffer_message(chat_id, message)`: Adds message to Redis buffer
- `handle_debounce(chat_id)`: Processes buffered messages after delay
- `debounce_tasks`: Dict tracking active asyncio tasks per chat

**Debounce Flow:**
```
Message 1 → Buffer → Start Debounce Timer (10s)
Message 2 → Buffer → Reset Timer
Message 3 → Buffer → Reset Timer
[10s delay] → Process All Messages → Send AI Response → Clear Buffer
```

**Redis Operations:**
```python
await redis_client.rpush(buffer_key, message)  # Add to buffer
await redis_client.lrange(buffer_key, 0, -1)   # Get all messages
await redis_client.expire(buffer_key, TTL)     # Set expiration
await redis_client.delete(buffer_key)          # Clear after processing
```

**Safety Features:**
- TTL prevents infinite buffer growth
- CancelledError handling for debounce resets
- Safe fallback response on AI errors

---

### `prompts.py` - Prompt Templates

**Purpose**: Defines LangChain prompt templates for context reformulation and Q&A.

**Key Prompts:**
- `contextualize_prompt`: Reformulates questions with conversation context
- `qa_prompt`: Main Q&A prompt with system instructions and context

**Default Prompts:**
```python
DEFAULT_CONTEXTUALIZE_PROMPT = (
    'Dado um historico de conversa e a pergunta mais recente do usuario, '
    'formule uma pergunta independente. Nao responda a pergunta.'
)

DEFAULT_CLT_SYSTEM_PROMPT = (
    'Voce e um agente de triagem trabalhista focado em CLT para respostas informativas. '
    'Use apenas os trechos de contexto recuperado para responder...'
)
```

**Template Structure:**
```python
contextualize_prompt = ChatPromptTemplate.from_messages([
    ('system', AI_CONTEXTUALIZE_PROMPT or DEFAULT_CONTEXTUALIZE_PROMPT),
    MessagesPlaceholder('chat_history'),
    ('human', '{input}'),
])
```

---

### `vectorstore.py` - Vector Store Management

**Purpose**: Manages document loading, embedding, and ChromaDB vector store for RAG.

**Key Functions:**
- `_extract_doc_metadata(file_path)`: Extracts theme metadata from filename
- `_get_embeddings()`: Creates HuggingFace or OpenAI embeddings
- `load_documents()`: Loads PDF/TXT documents from `rag_files/`
- `get_vectorstore()`: Creates or loads ChromaDB vector store

**Document Processing Flow:**
```
rag_files/*.pdf, *.txt
  ↓
Load Documents (PyPDFLoader/TextLoader)
  ↓
Extract Metadata (theme detection)
  ↓
Split Documents (RecursiveCharacterTextSplitter)
  ↓
Create Embeddings (HuggingFace/OpenAI)
  ↓
Store in ChromaDB (persist_directory)
  ↓
Move to rag_files/processed/
```

**Metadata Extraction:**
```python
def _extract_doc_metadata(file_path: str) -> dict:
    # Detects themes from filename:
    # 'ferias' → theme='ferias'
    # 'rescisao' → theme='rescisao'
    # 'jornada' or 'hora' → theme='jornada'
    # else → theme='geral'
```

**Chunking Configuration:**
```python
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,    # Characters per chunk
    chunk_overlap=200,  # Overlap between chunks
)
```

---

## Configuration Files

### `requirements.txt` - Python Dependencies

**Key Dependencies:**
- **Web Framework**: fastapi, uvicorn, starlette
- **LangChain**: langchain, langchain-core, langchain-community, langchain-openai, langchain-groq
- **Vector Store**: chromadb
- **Embeddings**: sentence-transformers, huggingface-hub, transformers
- **LLM APIs**: openai, groq
- **Data Storage**: redis
- **Document Processing**: pypdf, tiktoken
- **Utilities**: python-dotenv, requests, asyncio

**Total Packages**: ~130 packages (including transitive dependencies)

---

### `Dockerfile` - Bot Container

**Base Image**: `python:3.13`

**Build Steps:**
```dockerfile
FROM python:3.13
WORKDIR /app
COPY requirements.txt .
RUN apt update
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD uvicorn app:app --host 0.0.0.0 --port 8000
```

**Exposed Port**: 8000 (FastAPI)

---

### `docker-compose.yml` - Multi-Container Orchestration

**Services:**

| Service | Container Name | Image | Ports | Purpose |
|---------|---------------|-------|-------|---------|
| `evolution-api` | `evolution_api` | `atendai/evolution-api:v2.1.1` | 8080 | WhatsApp integration |
| `postgres` | `postgres` | `postgres:15` | 5432 | EvolutionAPI database |
| `redis` | `redis` | `redis:latest` | 6379 | Caching & message buffer |
| `bot` | `bot` | Build from `.` | 8000 | FastAPI webhook app |

**Volumes:**
- `evolution_instances`: EvolutionAPI instance data
- `postgres_data`: PostgreSQL persistent data
- `redis`: Redis data persistence
- `vectorstore_data`: ChromaDB persistence
- `rag_files`: RAG documents mount

**Dependencies:**
```
bot → evolution-api, redis
evolution-api → postgres, redis
```

---

### `.env.example` - Environment Template

**Sections:**
1. LLM Provider (OpenAI/Groq)
2. Embeddings Provider (HuggingFace/OpenAI)
3. AI Prompts (Contextualize & System)
4. EvolutionAPI Configuration
5. Database Configuration (PostgreSQL)
6. Cache Configuration (Redis)
7. RAG Configuration
8. Message Buffer Configuration

**Usage:**
```bash
cp .env.example .env
# Edit .env with actual values
```

---

### `.gitignore` - Git Ignore Rules

**Ignored Patterns:**
```
.env                    # Environment secrets
venv, .venv            # Python virtual environments
vectorstore_data        # Docker volume
vectorstore             # ChromaDB data
rag_files               # RAG documents
__pycache__/            # Python bytecode
.DS_store               # macOS metadata
.claude, claude         # Claude Code config
```

---

## Data Directories

### `rag_files/` - Knowledge Base Documents

**Purpose**: Store PDF and TXT documents for RAG indexing.

**Structure:**
```
rag_files/
├── document1.pdf       # Pending processing
├── document2.txt       # Pending processing
└── processed/          # Archive of processed documents
    ├── document1.pdf
    └── document2.txt
```

**Processing Behavior:**
- Documents are loaded at startup
- After loading, moved to `processed/` subdirectory
- Prevents duplicate processing

**Supported Formats:**
- `.pdf` - Parsed with PyPDFLoader
- `.txt` - Parsed with TextLoader

---

### `vectorstore/` - ChromaDB Persistence

**Purpose**: Persistent storage for vector embeddings.

**Contents:**
- ChromaDB index files
- Embedding vectors
- Document metadata

**Behavior:**
- Created automatically on first run
- Persists across container restarts
- Rebuilt when documents are added/removed

---

### `vectorstore_data/` - Docker Volume Mount

**Purpose**: Docker volume for ChromaDB persistence across container lifecycle.

**Mapped in docker-compose.yml:**
```yaml
volumes:
  - ./vectorstore_data:/app/vectorstore
```

---

### `media/` - Project Images

**Purpose**: Screenshots and visual documentation.

**Contents:**
- `1.png` - Screenshot 1
- `2.png` - Screenshot 2
- `3.png` - Screenshot 3

Used in README.md and [Project Images](project-images.md).

---

## Module Dependency Graph

```mermaid
graph TD
    app[app.py] --> message_buffer[message_buffer.py]
    message_buffer --> evolution_api[evolution_api.py]
    message_buffer --> chains[chains.py]
    message_buffer --> config[config.py]
    
    chains --> config
    chains --> memory[memory.py]
    chains --> vectorstore[vectorstore.py]
    chains --> prompts[prompts.py]
    
    evolution_api --> config
    memory --> config
    vectorstore --> config
    prompts --> config
```

**Dependency Layers:**

| Layer | Modules | Purpose |
|-------|---------|---------|
| **Entry Point** | `app.py` | Webhook handling |
| **Business Logic** | `message_buffer.py`, `chains.py` | Core functionality |
| **Infrastructure** | `evolution_api.py`, `memory.py`, `vectorstore.py` | External services |
| **Configuration** | `config.py`, `prompts.py` | Settings & templates |

---

## File Size Overview

| File | Lines | Purpose |
|------|-------|---------|
| `app.py` | ~50 | Webhook endpoint |
| `chains.py` | ~60 | RAG chain construction |
| `config.py` | ~70 | Environment variables |
| `evolution_api.py` | ~50 | API client |
| `memory.py` | ~20 | Memory management |
| `message_buffer.py` | ~90 | Message buffering |
| `prompts.py` | ~50 | Prompt templates |
| `vectorstore.py` | ~90 | Vector store |

**Total Application Code**: ~480 lines

---

## Extension Points

### Adding New LLM Providers

**File to modify**: `chains.py`

```python
def _get_chat_model():
    if LLM_PROVIDER == 'anthropic':
        return ChatAnthropic(model='claude-3-sonnet', ...)
    # Existing providers...
```

### Adding New Document Types

**File to modify**: `vectorstore.py`

```python
def load_documents():
    # Add support for .docx, .md, etc.
    if file.endswith('.docx'):
        loader = Docx2txtLoader(file)
```

### Adding New Endpoints

**File to modify**: `app.py`

```python
@app.get('/health')
async def health_check():
    return {'status': 'healthy'}
```

### Customizing Prompts

**File to modify**: `prompts.py` or `.env`

```env
AI_SYSTEM_PROMPT='Your custom prompt here...'
```

---

## Next Steps

→ [API Endpoints](api-endpoints.md) - Webhook and API documentation
→ [System Modeling](system-modeling.md) - Architecture diagrams and flows
→ [Development Guide](development.md) - Extending and customizing the project
