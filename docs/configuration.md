# Project Configuration

This document provides a comprehensive reference for configuring the WhatsApp AI Bot project.

## Configuration Overview

The project is configured via environment variables in the `.env` file. All variables are loaded by `config.py` at application startup.

## Environment Variables Reference

### LLM Provider Configuration

#### Provider Selection

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `LLM_PROVIDER` | `string` | `openai` | Yes | LLM provider: `openai` or `groq` |

**Example:**
```env
LLM_PROVIDER=openai
```

#### OpenAI Settings

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `OPENAI_API_KEY` | `string` | - | Yes* | OpenAI API key |
| `OPENAI_MODEL_NAME` | `string` | `gpt-4o-mini` | No | Model identifier |
| `OPENAI_MODEL_TEMPERATURE` | `float` | `0.0` | No | Sampling temperature (0.0-1.0) |

**Example:**
```env
OPENAI_API_KEY=sk-proj-abc123...
OPENAI_MODEL_NAME=gpt-4o-mini
OPENAI_MODEL_TEMPERATURE=0.0
```

**Available Models:**
- `gpt-4o-mini` (recommended, cost-effective)
- `gpt-4o` (higher quality, more expensive)
- `gpt-3.5-turbo` (legacy, faster)

#### Groq Settings

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `GROQ_API_KEY` | `string` | - | Yes* | Groq API key |
| `GROQ_MODEL_NAME` | `string` | `openai/gpt-oss-120b` | No | Model identifier |
| `GROQ_MODEL_TEMPERATURE` | `float` | `0.0` | No | Sampling temperature (0.0-1.0) |

**Example:**
```env
GROQ_API_KEY=gsk_abc123...
GROQ_MODEL_NAME=openai/gpt-oss-120b
GROQ_MODEL_TEMPERATURE=0.0
```

> *Either OpenAI or Groq credentials are required based on `LLM_PROVIDER`.

### Embedding Provider Configuration

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `EMBEDDING_PROVIDER` | `string` | `huggingface` | No | Provider: `huggingface` or `openai` |
| `HUGGINGFACE_EMBEDDING_MODEL` | `string` | `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | No | HuggingFace embedding model |

**Example:**
```env
EMBEDDING_PROVIDER=huggingface
HUGGINGFACE_EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

**OpenAI Embeddings:**
If using `EMBEDDING_PROVIDER=openai`, the system uses `OPENAI_API_KEY` for embeddings. No additional configuration needed.

**Recommended HuggingFace Models:**
- `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` (default, multilingual)
- `sentence-transformers/all-MiniLM-L6-v2` (English only, faster)
- `sentence-transformers/paraphrase-multilingual-mpnet-base-v2` (higher quality)

### Prompt Configuration

#### Contextualize Prompt

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `AI_CONTEXTUALIZE_PROMPT` | `string` | *(see below)* | No | Prompt for context reformulation |

**Default:**
```env
AI_CONTEXTUALIZE_PROMPT='Dado um historico de conversa e a pergunta mais recente do usuario, formule uma pergunta independente sem responder.'
```

**Purpose:** This prompt is used to reformulate user questions that reference previous conversation context into standalone questions for document retrieval.

#### System Prompt

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `AI_SYSTEM_PROMPT` | `string` | *(see below)* | No | Main system prompt defining bot behavior |

**Default:**
```env
AI_SYSTEM_PROMPT='Voce e um agente de triagem trabalhista focado em CLT para respostas informativas. Use somente o contexto recuperado para responder. Nao invente leis, artigos, incisos, sumulas ou jurisprudencia. Se houver ambiguidade, faca ate 2 perguntas curtas de clarificacao antes da orientacao final. Sempre que houver base, cite artigos e incisos. Se nao houver base suficiente, diga explicitamente que nao encontrou fundamento na base disponivel e recomende consulta com advogado trabalhista ou sindicato. Nunca se apresente como advogado e nao redija peticoes, defesas ou estrategia processual. Contexto recuperado: {context}'
```

**Purpose:** Defines the bot's role, constraints, response format, and behavior when knowledge is insufficient.

**Customization Tips:**
- Add your company/organization name
- Define specific response format
- Include escalation guidance
- Specify tone and language

**Example Custom Prompt:**
```env
AI_SYSTEM_PROMPT='Voce e o assistente virtual da Empresa XYZ, especializado em CLT. Responda em portugues brasileiro de forma clara e objetiva. Use apenas o contexto fornecido. Se nao souber, diga que nao encontrou informacao na base e recomende o RH. Cite sempre os artigos quando disponiveis. Contexto: {context}'
```

### EvolutionAPI Configuration

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `EVOLUTION_API_URL` | `string` | - | Yes | EvolutionAPI base URL |
| `EVOLUTION_INSTANCE_NAME` | `string` | - | Yes | WhatsApp instance name |
| `AUTHENTICATION_API_KEY` | `string` | - | Yes | EvolutionAPI auth key |
| `CONFIG_SESSION_PHONE_VERSION` | `string` | `2.3000.1015901307` | No | WhatsApp Web version |

**Example:**
```env
EVOLUTION_API_URL=http://evolution-api:8080
EVOLUTION_INSTANCE_NAME=my-bot-instance
AUTHENTICATION_API_KEY=B6D7EB19-CCD1-4965-B2F5-CE1234567890
CONFIG_SESSION_PHONE_VERSION=2.3000.1015901307
```

> **Critical**: `EVOLUTION_INSTANCE_NAME` must exactly match the name created in EvolutionAPI Manager (case-sensitive).

### RAG Configuration

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `VECTOR_STORE_PATH` | `string` | `vectorstore` | No | ChromaDB persistence directory |
| `RAG_FILES_DIR` | `string` | `rag_files` | No | Directory for RAG documents |

**Example:**
```env
VECTOR_STORE_PATH=vectorstore
RAG_FILES_DIR=rag_files
```

### Redis & Caching Configuration

| Variable | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `CACHE_REDIS_URI` | `string` | `redis://redis:6379/6` | No | Redis connection URI |
| `BUFFER_KEY_SUFIX` | `string` | `_msg_buffer` | No | Message buffer key suffix |
| `DEBOUNCE_SECONDS` | `float` | `10.0` | No | Debounce delay for message grouping |
| `BUFFER_TTL` | `int` | `300` | No | Buffer expiration time (seconds) |

**Example:**
```env
CACHE_REDIS_URI=redis://redis:6379/6
BUFFER_KEY_SUFIX=_msg_buffer
DEBOUNCE_SECONDS=10.0
BUFFER_TTL=300
```

**Debounce Behavior:**
- Messages within `DEBOUNCE_SECONDS` are grouped together
- After the delay, all buffered messages are processed as one
- `BUFFER_TTL` ensures buffers don't persist indefinitely

### EvolutionAPI Database Configuration

These variables configure EvolutionAPI's internal database settings:

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `DATABASE_ENABLED` | `bool` | `true` | Enable database |
| `DATABASE_PROVIDER` | `string` | `postgresql` | Database provider |
| `DATABASE_CONNECTION_URI` | `string` | `postgresql://postgres:postgres@postgres:5432/evolution?schema=public` | Connection string |
| `DATABASE_CONNECTION_CLIENT_NAME` | `string` | `evolution_exchange` | Client identifier |
| `DATABASE_SAVE_DATA_INSTANCE` | `bool` | `true` | Save instance data |
| `DATABASE_SAVE_DATA_NEW_MESSAGE` | `bool` | `true` | Save messages |
| `DATABASE_SAVE_MESSAGE_UPDATE` | `bool` | `true` | Save message updates |
| `DATABASE_SAVE_DATA_CONTACTS` | `bool` | `true` | Save contacts |
| `DATABASE_SAVE_DATA_CHATS` | `bool` | `true` | Save chats |
| `DATABASE_SAVE_DATA_LABELS` | `bool` | `true` | Save labels |
| `DATABASE_SAVE_DATA_HISTORIC` | `bool` | `true` | Save historic data |

### EvolutionAPI Cache Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `CACHE_REDIS_ENABLED` | `bool` | `true` | Enable Redis cache |
| `CACHE_REDIS_URI` | `string` | `redis://redis:6379/6` | Redis URI |
| `CACHE_REDIS_PREFIX_KEY` | `string` | `evolution` | Key prefix |
| `CACHE_REDIS_SAVE_INSTANCES` | `bool` | `false` | Save instances in cache |
| `CACHE_LOCAL_ENABLED` | `bool` | `false` | Enable local cache |

## Configuration Examples

### Minimal Configuration (OpenAI)

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
EVOLUTION_INSTANCE_NAME=my-instance
AUTHENTICATION_API_KEY=your-auth-key
```

### Minimal Configuration (Groq)

```env
LLM_PROVIDER=groq
GROQ_API_KEY=gsk-your-key-here
EVOLUTION_INSTANCE_NAME=my-instance
AUTHENTICATION_API_KEY=your-auth-key
```

### Full Production Configuration

```env
# LLM Provider
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-proj-abc123...
OPENAI_MODEL_NAME=gpt-4o-mini
OPENAI_MODEL_TEMPERATURE=0.0

# Embeddings
EMBEDDING_PROVIDER=huggingface
HUGGINGFACE_EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

# Prompts
AI_CONTEXTUALIZE_PROMPT='Dado um historico de conversa e a pergunta mais recente do usuario, formule uma pergunta independente sem responder.'
AI_SYSTEM_PROMPT='Voce e um agente de triagem trabalhista focado em CLT...'

# EvolutionAPI
EVOLUTION_API_URL=http://evolution-api:8080
EVOLUTION_INSTANCE_NAME=production-bot
AUTHENTICATION_API_KEY=B6D7EB19-CCD1-4965-B2F5-CE1234567890

# RAG
VECTOR_STORE_PATH=vectorstore
RAG_FILES_DIR=rag_files

# Redis
CACHE_REDIS_URI=redis://redis:6379/6
DEBOUNCE_SECONDS=10.0
BUFFER_TTL=300

# Database
DATABASE_ENABLED=true
DATABASE_PROVIDER=postgresql
DATABASE_CONNECTION_URI=postgresql://postgres:postgres@postgres:5432/evolution?schema=public
```

## Configuration Loading

The `config.py` module handles all environment variable loading and type conversion:

```python
# config.py excerpt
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

# Variables are loaded at module import
LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'openai').lower()
OPENAI_MODEL_TEMPERATURE = _to_float(os.getenv('OPENAI_MODEL_TEMPERATURE'), 0.0)
```

## Changing Configuration

### Method 1: Edit `.env` File

```bash
# Edit .env file
nano .env  # or your preferred editor

# Restart bot to apply changes
docker compose restart bot
```

### Method 2: Rebuild Containers

Some changes require a rebuild:

```bash
docker compose down
docker compose up --build
```

### Verify Configuration

Check bot logs to verify configuration:

```bash
docker compose logs bot | head -20
```

## Configuration Best Practices

### Security

- ✅ Never commit `.env` to version control
- ✅ Use `.env.example` as a template
- ✅ Rotate API keys periodically
- ✅ Use strong, unique API keys

### Performance

- ✅ Set `OPENAI_MODEL_TEMPERATURE=0.0` for consistent responses
- ✅ Use `gpt-4o-mini` for cost-effective production use
- ✅ Adjust `DEBOUNCE_SECONDS` based on user behavior (5-15s)
- ✅ Monitor Redis memory usage

### Development

- ✅ Use separate `.env.dev` for development
- ✅ Test with different LLM providers
- ✅ Adjust prompts for your specific use case
- ✅ Add RAG documents before production deployment

## Troubleshooting

### Invalid Configuration

**Symptom**: Bot fails to start or LLM errors

**Solution**:
```bash
# Verify .env syntax
cat .env

# Check for typos in variable names
# Ensure no extra spaces around = sign
```

### Wrong Instance Name

**Symptom**: Webhook events not received

**Solution**:
1. Check EvolutionAPI Manager for exact instance name
2. Update `EVOLUTION_INSTANCE_NAME` to match exactly
3. Restart bot: `docker compose restart bot`

### Prompts Not Applied

**Symptom**: Bot behavior doesn't match expectations

**Solution**:
1. Verify prompts are not empty in `.env`
2. Check for proper quoting (single quotes recommended)
3. Rebuild containers: `docker compose up --build`

## Next Steps

→ [System Modeling](system-modeling.md) - Architecture and data flow diagrams
→ [Development Guide](development.md) - Customizing and extending the project
