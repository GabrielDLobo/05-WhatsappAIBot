# Guidelines & Standards

This document outlines coding standards, architectural patterns, and best practices for the WhatsApp AI Bot project.

## Code Style Guidelines

### Python Style Guide

This project follows **PEP 8** with the following conventions:

#### Indentation & Formatting

- Use **4 spaces** for indentation (no tabs)
- Maximum line length: **120 characters**
- Use trailing commas in multi-line structures

```python
# Good
headers = {
    'apikey': EVOLUTION_AUTHENTICATION_API_KEY,
    'Content-Type': 'application/json',
}

# Bad
headers = {'apikey': EVOLUTION_AUTHENTICATION_API_KEY, 'Content-Type': 'application/json'}
```

#### Naming Conventions

| Type | Convention | Example |
|------|------------|---------|
| Variables | `snake_case` | `chat_id`, `message_text` |
| Functions | `snake_case` | `send_whatsapp_message()`, `get_vectorstore()` |
| Classes | `PascalCase` | `ChatPromptTemplate` |
| Constants | `UPPER_SNAKE_CASE` | `LLM_PROVIDER`, `REDIS_URL` |
| Private functions | Leading underscore | `_extract_message()`, `_to_float()` |

```python
# Module-level constants
DEBOUNCE_SECONDS = 10.0
BUFFER_TTL = 300

# Function names
def get_session_history(session_id: str) -> BaseChatMessageHistory:
    pass

# Private helper functions
def _extract_doc_metadata(file_path: str) -> dict:
    pass
```

#### Type Hints

**All functions must include type hints:**

```python
# Good
def send_whatsapp_message(number: str, text: str) -> Optional[requests.Response]:
    """Send a text message to a WhatsApp number using Evolution API."""
    pass

# Bad
def send_whatsapp_message(number, text):
    pass
```

**Common type imports:**
```python
from typing import Dict, Any, Optional, List
```

#### Docstrings

Use **Google-style docstrings** for all public functions and classes:

```python
def get_rag_chain():
    """Create a RAG chain combining document retrieval with LLM generation.
    
    Returns:
        A configured retrieval chain combining history-aware retriever
        with question-answering chain.
    """
    pass
```

**For simple functions, single-line docstrings are acceptable:**
```python
def _to_float(value: str, default: float) -> float:
    """Convert env var to float with fallback."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default
```

### File Organization

#### Module Structure

Each Python file should follow this import order:

```python
"""Module docstring describing purpose."""

# 1. Standard library imports
import os
import asyncio
from typing import Dict, Any
from pathlib import Path

# 2. Third-party imports
import requests
from fastapi import FastAPI, Request
from langchain_openai import ChatOpenAI

# 3. Local application imports
from config import LLM_PROVIDER, OPENAI_API_KEY
from memory import get_session_history
from prompts import qa_prompt
```

#### File Size Guidelines

- Keep files under **300 lines** when possible
- Split large modules into logical submodules
- Group related functionality together

**Current project structure:**
```
app.py              → FastAPI webhook endpoints
chains.py           → LangChain RAG orchestration
config.py           → Environment variable management
evolution_api.py    → EvolutionAPI client
memory.py           → Conversation memory handling
message_buffer.py   → Message debouncing logic
prompts.py          → Prompt templates
vectorstore.py      → Vector store management
```

## Architecture Patterns

### Separation of Concerns

Each module has a single, well-defined responsibility:

| Module | Responsibility |
|--------|---------------|
| `app.py` | HTTP webhook handling |
| `chains.py` | LLM chain construction |
| `config.py` | Configuration management |
| `evolution_api.py` | External API communication |
| `memory.py` | Chat history persistence |
| `message_buffer.py` | Message aggregation |
| `prompts.py` | Prompt template definitions |
| `vectorstore.py` | Document indexing & retrieval |

### Dependency Injection

Configuration is centralized in `config.py`:

```python
# Good: Import configuration values
from config import LLM_PROVIDER, OPENAI_MODEL_NAME

def _get_chat_model():
    if LLM_PROVIDER == 'groq':
        return ChatGroq(model=GROQ_MODEL_NAME, ...)
    return ChatOpenAI(model=OPENAI_MODEL_NAME, ...)
```

**Avoid hardcoding configuration:**
```python
# Bad: Hardcoded values
def _get_chat_model():
    return ChatOpenAI(model='gpt-4o-mini', ...)  # Don't do this
```

### Error Handling

#### Use Try-Except Blocks

```python
# Good: Explicit error handling
try:
    response = requests.post(url=url, json=payload, headers=headers)
    if response.status_code == 200:
        logger.info(f"Message sent successfully to {number}")
    else:
        logger.warning(f"Unexpected response status {response.status_code}")
    return response
except requests.exceptions.RequestException as e:
    logger.error(f"Failed to send message to {number}: {str(e)}")
    return None
```

#### Provide Safe Fallbacks

```python
# Good: Fallback response
DEFAULT_SAFE_RESPONSE = (
    'Nao consegui localizar base suficiente para responder com seguranca agora. '
    'Reformule sua pergunta indicando tema da CLT (ex.: ferias, rescisao, horas extras).'
)

try:
    ai_result = conversational_rag_chain.invoke(...)
    ai_response = ai_result.get('answer') or DEFAULT_SAFE_RESPONSE
except Exception as chain_error:
    logger.exception('Erro ao gerar resposta: %s', chain_error)
    ai_response = DEFAULT_SAFE_RESPONSE
```

### Logging Standards

#### Use Python's Logging Module

```python
import logging

logger = logging.getLogger(__name__)

# Log levels
logger.debug("Detailed debug info")      # DEBUG: Detailed information
logger.info("Normal operation")           # INFO: Expected operation
logger.warning("Unusual but handled")     # WARNING: Unexpected but handled
logger.error("Error occurred")            # ERROR: Problem occurred
logger.critical("Critical failure")       # CRITICAL: Serious failure
```

#### Simple Print Statements (Development)

For development, simple print statements are acceptable:

```python
def log(*args) -> None:
    """Simple logging function for buffer operations."""
    print('[BUFFER]', *args)

log(f'Mensagem adicionada ao buffer de {chat_id}: {message}')
```

## API Design Standards

### FastAPI Endpoints

#### Endpoint Structure

```python
@app.post('/webhook')
async def webhook(request: Request) -> Dict[str, str]:
    """Webhook endpoint for receiving WhatsApp messages from Evolution API."""
    try:
        data = await request.json()
        # Process request
        return {'status': 'ok', 'chat_id': chat_id}
    except Exception as e:
        print(f"Error in webhook: {e}")
        return {'status': 'error', 'detail': str(e)}
```

#### Response Format

All endpoints should return consistent JSON responses:

```python
# Success response
{
    'status': 'ok',
    'chat_id': '5511999999999@s.whatsapp.net',
    'message_received': True
}

# Error response
{
    'status': 'error',
    'detail': 'Error description'
}

# Ignored event
{
    'status': 'ignored',
    'reason': 'event_not_supported:MESSAGE_REACTION'
}
```

### HTTP Methods

| Method | Usage | Example |
|--------|-------|---------|
| `POST` | Webhook events, sending messages | `/webhook` |
| `GET` | Health checks, status | `/health` (future) |

## LangChain Patterns

### Chain Construction

```python
# Good: Modular chain construction
def get_rag_chain():
    """Create a RAG chain combining document retrieval with LLM generation."""
    llm = _get_chat_model()
    retriever = get_vectorstore().as_retriever(search_kwargs={'k': 5})
    
    history_aware_retriever = create_history_aware_retriever(
        llm, retriever, contextualize_prompt
    )
    
    question_answer_chain = create_stuff_documents_chain(
        llm=llm,
        prompt=qa_prompt,
    )
    
    return create_retrieval_chain(
        history_aware_retriever, 
        question_answer_chain
    )
```

### Prompt Design

Use `ChatPromptTemplate` with clear message roles:

```python
contextualize_prompt = ChatPromptTemplate.from_messages([
    ('system', AI_CONTEXTUALIZE_PROMPT or DEFAULT_CONTEXTUALIZE_PROMPT),
    MessagesPlaceholder('chat_history'),
    ('human', '{input}'),
])
```

### Memory Management

```python
# Good: Session-based memory
def get_conversational_rag_chain():
    rag_chain = get_rag_chain()
    return RunnableWithMessageHistory(
        runnable=rag_chain,
        get_session_history=get_session_history,
        input_messages_key='input',
        history_messages_key='chat_history',
        output_messages_key='answer',
    )
```

## Security Standards

### Secret Management

- ✅ **Never** hardcode API keys or secrets
- ✅ **Always** use environment variables
- ✅ **Never** commit `.env` to version control
- ✅ **Use** `.env.example` as a template

```python
# Good: Environment variable
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# Bad: Hardcoded secret
OPENAI_API_KEY = 'sk-proj-abc123...'  # NEVER DO THIS
```

### Input Validation

```python
# Good: Validate extracted data
extracted = _extract_message(data)
chat_id = extracted['chat_id']
message = extracted['message']

# Filter group messages
if chat_id and message and '@g.us' not in chat_id:
    await buffer_message(chat_id=chat_id, message=message)
```

### Error Messages

**Don't expose internal details:**
```python
# Good: Generic error message
return {'status': 'error', 'detail': 'Internal server error'}

# Bad: Exposing internals
return {'status': 'error', 'detail': f'Database connection failed: {db_password}'}
```

## Docker Standards

### Dockerfile Best Practices

```dockerfile
# Use specific base version
FROM python:3.13

WORKDIR /app

# Copy dependencies first (better caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

EXPOSE 8000

CMD uvicorn app:app --host 0.0.0.0 --port 8000
```

### Docker Compose Standards

```yaml
# Use named services
services:
  bot:
    build: .
    container_name: bot
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - evolution-api
      - redis
    restart: always
```

**Naming conventions:**
- Service names: `lowercase-with-hyphens`
- Container names: `lowercase_underscores`
- Volume names: `lowercase_with_underscores`

## Testing Standards

### Unit Tests (Future)

When adding tests, follow these patterns:

```python
def test_extract_message_conversation():
    """Test extraction of conversation message."""
    data = {
        'data': {
            'key': {'remoteJid': '5511999999999@s.whatsapp.net'},
            'message': {'conversation': 'Hello'}
        }
    }
    result = _extract_message(data)
    assert result['chat_id'] == '5511999999999@s.whatsapp.net'
    assert result['message'] == 'Hello'
```

### Test File Naming

- Test files: `test_<module_name>.py`
- Test functions: `test_<function_name>_<scenario>()`

## Documentation Standards

### Markdown Files

- Use **ATX-style headers** (`#`, `##`, `###`)
- Use **fenced code blocks** with language specification
- Include **table of contents** for long documents
- Use **relative links** for internal documentation

### Code Comments

```python
# Good: Explain WHY, not WHAT
# Cancel existing debounce task to prevent duplicate processing
if debounce_tasks.get(chat_id):
    debounce_tasks[chat_id].cancel()

# Bad: Repeating code logic
# Set debounce_tasks[chat_id] to the new task
debounce_tasks[chat_id] = asyncio.create_task(handle_debounce(chat_id))
```

## Git Standards

### Commit Messages

Follow **Conventional Commits** format:

```
<type>(<scope>): <description>

[optional body]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Test additions or changes
- `chore`: Build process or auxiliary tool changes

**Examples:**
```
feat(message_buffer): add debounce cancellation logic
fix(evolution_api): handle timeout errors gracefully
docs(readme): update installation instructions
refactor(chains): extract chat model creation to separate function
```

### Branch Naming

- `feature/<description>` - New features
- `fix/<description>` - Bug fixes
- `docs/<description>` - Documentation updates
- `refactor/<description>` - Code refactoring

## Performance Standards

### Async Operations

Use async/await for I/O operations:

```python
# Good: Async Redis operations
async def buffer_message(chat_id: str, message: str) -> None:
    buffer_key = f'{chat_id}{BUFFER_KEY_SUFIX}'
    await redis_client.rpush(buffer_key, message)
    await redis_client.expire(buffer_key, int(BUFFER_TTL))
```

### Resource Management

```python
# Good: Clean up resources
await redis_client.delete(buffer_key)

# Good: Handle task cancellation
except asyncio.CancelledError:
    log(f'Debounce cancelado para {chat_id}')
    raise
```

## Review Checklist

Before submitting changes, verify:

- [ ] Code follows PEP 8 style guidelines
- [ ] All functions have type hints and docstrings
- [ ] Error handling includes safe fallbacks
- [ ] No hardcoded secrets or configuration
- [ ] Imports are organized (stdlib, third-party, local)
- [ ] Docker files follow best practices
- [ ] Documentation is updated if needed
- [ ] Commit messages follow Conventional Commits

## Next Steps

→ [Project Structure](project-structure.md) - Detailed directory layout
→ [Development Guide](development.md) - Development workflow and customization
