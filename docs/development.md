# Development

This guide covers development workflows, customization techniques, and best practices for extending the WhatsApp AI Bot project.

## Development Environment Setup

### Local Development (Without Docker)

For rapid development and testing, you can run the bot locally.

#### Prerequisites

- Python 3.13+
- Redis server running on localhost
- Access to EvolutionAPI instance

#### Setup Steps

```bash
# Clone repository
git clone https://github.com/GabrielDLobo/05-WhatsappAIBot.git
cd 05-WhatsappAIBot

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your configuration
```

#### Run Locally

```bash
# Start FastAPI with hot reload
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

**Access:**
- Webhook endpoint: `http://localhost:8000/webhook`
- API docs: `http://localhost:8000/docs`

#### Point EvolutionAPI to Local Bot

In EvolutionAPI Manager, set webhook URL:
```
http://host.docker.internal:8000/webhook
```

> **Note**: Use `host.docker.internal` if EvolutionAPI is in Docker and bot is running locally.

---

## Code Architecture

### Module Responsibilities

Understanding each module's role is crucial for effective development.

```mermaid
graph TD
    A[app.py] -->|Receives webhook| B[message_buffer.py]
    B -->|After debounce| C[chains.py]
    C -->|Uses| D[config.py]
    C -->|Uses| E[memory.py]
    C -->|Uses| F[vectorstore.py]
    C -->|Uses| G[prompts.py]
    B -->|Sends reply| H[evolution_api.py]
    
    style A fill:#e1f5ff
    style B fill:#fff4e1
    style C fill:#e8f5e9
    style H fill:#fce4ec
```

### Execution Flow

```
User Message → EvolutionAPI → /webhook (app.py)
  → buffer_message() (message_buffer.py)
  → [Debounce 10s]
  → Get buffered messages
  → Get chat history (memory.py)
  → Retrieve documents (vectorstore.py)
  → Generate response (chains.py + prompts.py)
  → Send reply (evolution_api.py)
```

---

## Customization Guide

### Adding a New LLM Provider

To add support for a new LLM provider (e.g., Anthropic):

#### Step 1: Add Configuration Variables

**File**: `config.py`

```python
# Anthropic configuration
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
ANTHROPIC_MODEL_NAME = os.getenv('ANTHROPIC_MODEL_NAME', 'claude-3-sonnet-20240229')
ANTHROPIC_MODEL_TEMPERATURE = _to_float(os.getenv('ANTHROPIC_MODEL_TEMPERATURE'), 0.0)
```

#### Step 2: Install Dependencies

```bash
pip install langchain-anthropic
```

Add to `requirements.txt`:
```
langchain-anthropic==0.1.0
```

#### Step 3: Update Chain Construction

**File**: `chains.py`

```python
from langchain_anthropic import ChatAnthropic

def _get_chat_model():
    """Build the configured chat model provider."""
    if LLM_PROVIDER == 'groq':
        return ChatGroq(
            model=GROQ_MODEL_NAME,
            temperature=GROQ_MODEL_TEMPERATURE,
        )
    elif LLM_PROVIDER == 'anthropic':
        return ChatAnthropic(
            model=ANTHROPIC_MODEL_NAME,
            temperature=ANTHROPIC_MODEL_TEMPERATURE,
        )
    
    return ChatOpenAI(
        model=OPENAI_MODEL_NAME,
        temperature=OPENAI_MODEL_TEMPERATURE,
    )
```

#### Step 4: Update Environment File

**File**: `.env`

```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-key
ANTHROPIC_MODEL_NAME=claude-3-sonnet-20240229
ANTHROPIC_MODEL_TEMPERATURE=0.0
```

---

### Adding New Document Types

To support additional document formats (e.g., `.docx`, `.md`):

#### Step 1: Install Loader Dependencies

```bash
pip install docx2txt
```

Add to `requirements.txt`:
```
docx2txt==0.8
```

#### Step 2: Update Document Loading

**File**: `vectorstore.py`

```python
from langchain_community.document_loaders import (
    PyPDFLoader, 
    TextLoader, 
    Docx2txtLoader,
    UnstructuredMarkdownLoader,
)

def load_documents():
    """Load and process documents from RAG files directory."""
    docs = []
    processed_dir = os.path.join(RAG_FILES_DIR, 'processed')
    os.makedirs(processed_dir, exist_ok=True)
    
    files = [
        os.path.join(RAG_FILES_DIR, f)
        for f in os.listdir(RAG_FILES_DIR)
        if f.endswith(('.pdf', '.txt', '.docx', '.md'))
    ]
    
    for file in files:
        # Select loader based on file type
        if file.endswith('.pdf'):
            loader = PyPDFLoader(file)
        elif file.endswith('.docx'):
            loader = Docx2txtLoader(file)
        elif file.endswith('.md'):
            loader = UnstructuredMarkdownLoader(file)
        else:
            loader = TextLoader(file)
        
        loaded_docs = loader.load()
        metadata = _extract_doc_metadata(file)
        
        for doc in loaded_docs:
            doc.metadata.update(metadata)
        
        docs.extend(loaded_docs)
        dest_path = os.path.join(processed_dir, os.path.basename(file))
        shutil.move(file, dest_path)
    
    return docs
```

---

### Customizing Prompts

#### Modify System Prompt via Environment

**File**: `.env`

```env
AI_SYSTEM_PROMPT='Voce e o assistente virtual da Empresa XYZ. Responda em portugues brasileiro de forma clara e objetiva. Use apenas o contexto fornecido. Se nao souber, diga que nao encontrou informacao na base e recomende o RH. Cite sempre os artigos quando disponiveis. Contexto: {context}'
```

#### Add Custom Prompt Templates

**File**: `prompts.py`

```python
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

# Custom prompt for legal analysis
LEGAL_ANALYSIS_PROMPT = ChatPromptTemplate.from_messages([
    ('system', '''Voce e um especialista em direito trabalhista. Analise a seguinte pergunta e contexto:

1. Identifique o tema principal (ferias, rescisao, jornada, etc.)
2. Liste os artigos relevantes encontrados no contexto
3. Forneça uma resposta estruturada com:
   - Resumo objetivo
   - Fundamentacao legal
   - Orientacoes praticas

Contexto: {context}'''),
    MessagesPlaceholder('chat_history'),
    ('human', '{input}'),
])
```

---

### Adding New Endpoints

#### Health Check Endpoint

**File**: `app.py`

```python
@app.get('/health')
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        'status': 'healthy',
        'version': '1.0.0',
        'llm_provider': LLM_PROVIDER,
    }
```

#### Admin Reindex Endpoint

```python
@app.post('/admin/reindex')
async def reindex_documents():
    """Trigger RAG document reindexing."""
    try:
        from vectorstore import get_vectorstore
        # Force reload by clearing cache or rebuilding
        return {'status': 'ok', 'message': 'Reindexing triggered'}
    except Exception as e:
        return {'status': 'error', 'detail': str(e)}
```

---

### Extending Message Buffer

#### Add Message Count Limit

**File**: `message_buffer.py`

```python
MAX_BUFFER_SIZE = 50  # Maximum messages per buffer

async def buffer_message(chat_id: str, message: str) -> None:
    """Add message to buffer and trigger debounce processing."""
    buffer_key = f'{chat_id}{BUFFER_KEY_SUFIX}'
    
    # Check buffer size
    current_size = await redis_client.llen(buffer_key)
    if current_size >= MAX_BUFFER_SIZE:
        log(f'Buffer full for {chat_id}, processing immediately')
        await handle_debounce(chat_id)
        return
    
    await redis_client.rpush(buffer_key, message)
    await redis_client.expire(buffer_key, int(BUFFER_TTL))
    
    # ... rest of the function
```

---

## Debugging

### Enable Debug Logging

**File**: `config.py` or `.env`

```env
LOG_LEVEL=DEBUG
```

**File**: `app.py`

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
```

### Debug RAG Retrieval

**File**: `chains.py`

```python
def get_rag_chain():
    llm = _get_chat_model()
    retriever = get_vectorstore().as_retriever(search_kwargs={'k': 5})
    
    # Debug: Log retrieved documents
    def log_retrieved_docs(docs):
        print(f"Retrieved {len(docs)} documents:")
        for i, doc in enumerate(docs):
            print(f"  [{i}] {doc.metadata.get('arquivo', 'unknown')}: {doc.page_content[:100]}...")
        return docs
    
    # Add logging wrapper
    # ... rest of chain construction
```

### Inspect Redis Data

```bash
# Connect to Redis
docker exec -it redis redis-cli

# List all keys
KEYS *

# View chat history
LRANGE <session_id>:messages 0 -1

# View message buffer
LRANGE <chat_id>_msg_buffer 0 -1

# Check TTL
TTL <key>
```

---

## Testing Locally

### Manual Webhook Testing

```bash
# Test with curl
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "event": "MESSAGES_UPSERT",
    "data": {
      "key": {
        "remoteJid": "5511999999999@s.whatsapp.net"
      },
      "message": {
        "conversation": "Quantos dias de férias eu tenho direito?"
      }
    }
  }'
```

### Using Python Test Script

**File**: `test_webhook.py`

```python
import requests
import json

url = "http://localhost:8000/webhook"

payload = {
    "event": "MESSAGES_UPSERT",
    "data": {
        "key": {
            "remoteJid": "5511999999999@s.whatsapp.net"
        },
        "message": {
            "conversation": "Como funciona a rescisão sem justa causa?"
        }
    }
}

response = requests.post(url, json=payload)
print(f"Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
```

---

## Development Workflow

### Feature Development Process

```mermaid
flowchart LR
    A[Create Branch] --> B[Implement Feature]
    B --> C[Test Locally]
    C --> D[Update Docs]
    D --> E[Commit Changes]
    E --> F[Push & PR]
    F --> G[Code Review]
    G --> H[Merge to Main]
```

### Branch Naming

```bash
# Feature branch
git checkout -b feature/add-anthropic-support

# Bug fix branch
git checkout -b fix/webhook-validation

# Documentation branch
git checkout -b docs/update-installation-guide
```

### Commit Messages

Follow Conventional Commits format:

```bash
# New feature
git commit -m "feat(llm): add Anthropic Claude support"

# Bug fix
git commit -m "fix(buffer): prevent duplicate message processing"

# Documentation
git commit -m "docs(readme): update installation instructions"

# Refactoring
git commit -m "refactor(chains): extract model creation to helper"

# Style changes
git commit -m "style: format code according to PEP 8"

# Tests
git commit -m "test(webhook): add unit tests for message extraction"
```

---

## Performance Optimization

### Optimize Document Chunking

**File**: `vectorstore.py`

```python
# Adjust chunk size based on document type
def get_text_splitter(chunk_size: int = 1000, chunk_overlap: int = 200):
    """Get text splitter with configurable parameters."""
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""],
    )
```

### Cache Embeddings

For faster development iterations:

```python
# Use local embedding cache
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_cached_embedding(text: str):
    """Cache embeddings to avoid recomputation."""
    return _get_embeddings().embed_query(text)
```

### Optimize RAG Retrieval

```python
# Use metadata filtering
retriever = get_vectorstore().as_retriever(
    search_kwargs={
        'k': 5,
        'filter': {'tema': 'ferias'}  # Filter by theme
    }
)
```

---

## Common Development Tasks

### Add New Environment Variable

1. Add to `.env.example` with default value
2. Load in `config.py` with fallback
3. Document in configuration.md

### Add New Dependency

1. Install with pip: `pip install package-name`
2. Add to `requirements.txt`: `package-name==version`
3. Rebuild Docker: `docker compose build`

### Update LLM Model

1. Update `.env`: `OPENAI_MODEL_NAME=gpt-4o`
2. Restart bot: `docker compose restart bot`

### Clear Vector Store

```bash
# Delete vector store data
rm -rf vectorstore_data/*
rm -rf vectorstore/*

# Rebuild containers
docker compose up --build
```

### Reset Message Buffers

```bash
# Connect to Redis
docker exec -it redis redis-cli

# Clear all buffer keys
KEYS *_msg_buffer
DEL <key1> <key2> ...

# Or flush all Redis data (development only)
FLUSHALL
```

---

## IDE Configuration

### VS Code Settings

**File**: `.vscode/settings.json`

```json
{
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "python.formatting.provider": "black",
    "editor.formatOnSave": true,
    "python.testing.pytestEnabled": true,
    "python.testing.unittestEnabled": false
}
```

### Recommended Extensions

- Python (Microsoft)
- Pylance
- Black Formatter
- Docker
- YAML

---

## Code Quality Tools

### Install Linting Tools

```bash
pip install black flake8 mypy pylint
```

### Run Formatters

```bash
# Format all Python files
black .

# Check style
flake8 .

# Type checking
mypy .
```

### Pre-commit Hooks (Future)

```bash
# Install pre-commit
pip install pre-commit

# Create .pre-commit-config.yaml
# Add hooks for black, flake8, etc.

# Install hooks
pre-commit install
```

---

## Troubleshooting Development Issues

### Import Errors

```bash
# Ensure virtual environment is activated
python -c "import sys; print(sys.executable)"

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Docker Build Fails

```bash
# Clear Docker cache
docker system prune -a

# Build without cache
docker compose build --no-cache

# Check Dockerfile syntax
docker build -t test .
```

### Redis Connection Refused

```bash
# Check if Redis is running
docker compose ps redis

# Test Redis connection
docker exec -it redis redis-cli ping
# Expected: PONG

# Check Redis logs
docker compose logs redis
```

### LLM API Errors

```bash
# Test OpenAI API
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"

# Check API key is loaded
python -c "from config import OPENAI_API_KEY; print(OPENAI_API_KEY)"
```

---

## Next Steps

→ [Testing Guide](testing.md) - Testing strategies and procedures
→ [Deployment Guide](deployment.md) - Production deployment
→ [Contributing Guide](contributing.md) - How to contribute
