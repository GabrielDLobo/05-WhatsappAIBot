# Authentication & Security

This document provides a comprehensive guide to authentication, security measures, and best practices for the WhatsApp AI Bot project.

## Security Overview

The project operates within a Docker network with multiple security layers protecting API keys, user data, and system integrity.

### Security Principles

| Principle | Implementation | Status |
|-----------|---------------|--------|
| **Confidentiality** | Environment variables for secrets | ✅ Implemented |
| **Integrity** | Input validation and filtering | ✅ Implemented |
| **Availability** | Error handling and safe fallbacks | ✅ Implemented |
| **Authentication** | API key-based auth for external services | ✅ Implemented |
| **Authorization** | Instance name validation | ✅ Implemented |
| **Audit** | Basic logging | ⚠️ Partial |

---

## Authentication Mechanisms

### 1. EvolutionAPI Authentication

The bot authenticates with EvolutionAPI to send WhatsApp messages.

#### Configuration

```env
AUTHENTICATION_API_KEY=YOUR_AUTH_API_KEY
EVOLUTION_INSTANCE_NAME=YOUR_INSTANCE_NAME
EVOLUTION_API_URL=http://evolution-api:8080
```

#### Authentication Flow

```mermaid
sequenceDiagram
    participant Bot as Bot Application
    participant Config as Environment Config
    participant EvoAPI as EvolutionAPI
    participant DB as PostgreSQL

    Bot->>Config: Load AUTHENTICATION_API_KEY
    Config-->>Bot: Return API key
    
    Bot->>Config: Load EVOLUTION_INSTANCE_NAME
    Config-->>Bot: Return instance name
    
    Bot->>EvoAPI: POST /message/sendText/{instance}
    Note over Bot,EvoAPI: Header: apikey={AUTHENTICATION_API_KEY}
    
    EvoAPI->>DB: Validate instance exists
    DB-->>EvoAPI: Instance found
    
    EvoAPI->>EvoAPI: Verify API key
    alt Valid Key
        EvoAPI-->>Bot: 200 OK - Message sent
    else Invalid Key
        EvoAPI-->>Bot: 401 Unauthorized
    end
```

#### Security Measures

- ✅ API key transmitted via HTTP header
- ✅ Instance name validation (must match exactly)
- ✅ Internal Docker network communication only
- ⚠️ No key rotation mechanism
- ⚠️ No rate limiting on API calls

#### Implementation

```python
# evolution_api.py
def send_whatsapp_message(number: str, text: str) -> Optional[requests.Response]:
    url = f'{EVOLUTION_API_URL}/message/sendText/{EVOLUTION_INSTANCE_NAME}'
    
    headers = {
        'apikey': EVOLUTION_AUTHENTICATION_API_KEY,  # Authentication header
        'Content-Type': 'application/json'
    }
    
    payload = {
        'number': number,
        'text': text,
    }
    
    try:
        response = requests.post(url=url, json=payload, headers=headers)
        return response
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to send message to {number}: {str(e)}")
        return None
```

---

### 2. LLM Provider Authentication

The bot authenticates with OpenAI or Groq to generate AI responses.

#### OpenAI Authentication

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-openai-key
```

**Usage:**
```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model=OPENAI_MODEL_NAME,
    temperature=OPENAI_MODEL_TEMPERATURE,
)
# OPENAI_API_KEY is automatically loaded from environment
```

#### Groq Authentication

```env
LLM_PROVIDER=groq
GROQ_API_KEY=gsk-your-groq-key
```

**Usage:**
```python
from langchain_groq import ChatGroq

llm = ChatGroq(
    model=GROQ_MODEL_NAME,
    temperature=GROQ_MODEL_TEMPERATURE,
)
# GROQ_API_KEY is automatically loaded from environment
```

#### Security Measures

- ✅ API keys stored in environment variables (not hardcoded)
- ✅ HTTPS encryption for all external API calls
- ✅ Keys transmitted via secure headers
- ✅ Automatic key management by LangChain libraries
- ⚠️ No usage monitoring or quota enforcement

---

### 3. Redis Authentication

The bot connects to Redis for message buffering and chat history.

#### Configuration

```env
CACHE_REDIS_URI=redis://redis:6379/6
```

**Connection:**
```python
import redis.asyncio as redis

redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)
```

#### Security Measures

- ✅ Internal Docker network only
- ✅ No password required (internal network)
- ⚠️ No Redis AUTH configured (default)
- ⚠️ No TLS encryption (internal network)

**Recommendation for Production:**
```env
# Use Redis with authentication
CACHE_REDIS_URI=redis://:password@redis:6379/6

# Or use TLS
CACHE_REDIS_URI=rediss://redis:6379/6
```

---

## Secret Management

### Environment Variables

All secrets are stored in the `.env` file and loaded at runtime.

#### Secret Variables

| Variable | Type | Sensitivity | Storage |
|----------|------|-------------|---------|
| `OPENAI_API_KEY` | API Key | **HIGH** | `.env` file |
| `GROQ_API_KEY` | API Key | **HIGH** | `.env` file |
| `AUTHENTICATION_API_KEY` | API Key | **HIGH** | `.env` file |
| `DATABASE_CONNECTION_URI` | Connection String | **MEDIUM** | `.env` file |
| `CACHE_REDIS_URI` | Connection String | **LOW** | `.env` file |

### .gitignore Protection

The `.gitignore` file ensures secrets are never committed to version control:

```gitignore
.env                    # Environment variables (secrets)
.env.local              # Local environment
.env.production         # Production environment
```

### Best Practices

✅ **DO:**
```bash
# Copy template and edit
cp .env.example .env
nano .env

# Verify .env is ignored
git status  # .env should not appear
```

❌ **DON'T:**
```bash
# Never commit .env
git add .env  # DON'T DO THIS

# Never hardcode secrets
OPENAI_API_KEY = 'sk-proj-abc123...'  # DON'T DO THIS IN CODE
```

---

## Input Validation & Filtering

### Webhook Input Validation

The bot validates incoming webhook payloads before processing.

#### Validation Steps

```mermaid
flowchart TD
    A[Receive POST /webhook] --> B{Valid JSON?}
    B -->|No| C[Return Error]
    B -->|Yes| D{Event Type?}
    D -->|Not MESSAGES_UPSERT| E[Return Ignored]
    D -->|MESSAGES_UPSERT| F{Has chat_id?}
    F -->|No| G[Return OK, no processing]
    F -->|Yes| H{Has message?}
    H -->|No| G
    H -->|Yes| I{Is Group Chat?}
    I -->|Yes @g.us| J[Skip processing]
    I -->|No| K[Buffer message]
```

#### Implementation

```python
@app.post('/webhook')
async def webhook(request: Request) -> Dict[str, str]:
    try:
        data = await request.json()  # Validate JSON
        event = data.get('event')
        
        # Filter event type
        if event and event != 'MESSAGES_UPSERT':
            return {'status': 'ignored', 'reason': f'event_not_supported:{event}'}
        
        extracted = _extract_message(data)
        chat_id = extracted['chat_id']
        message = extracted['message']
        
        # Filter group chats
        if chat_id and message and '@g.us' not in chat_id:
            await buffer_message(chat_id=chat_id, message=message)
        
        return {'status': 'ok', 'chat_id': chat_id, 'message_received': bool(message)}
    
    except Exception as e:
        print(f"Error in webhook: {e}")
        return {'status': 'error', 'detail': str(e)}
```

#### Message Extraction

```python
def _extract_message(data: Dict[str, Any]) -> Dict[str, str]:
    """Extract chat id and message text from different Evolution payload shapes."""
    payload = data.get('data') or {}
    key = payload.get('key') or {}
    message_obj = payload.get('message') or {}
    
    chat_id = key.get('remoteJid')
    message_text = (
        message_obj.get('conversation')
        or (message_obj.get('extendedTextMessage') or {}).get('text')
        or (message_obj.get('imageMessage') or {}).get('caption')
        or ''
    )
    
    return {
        'chat_id': chat_id,
        'message': message_text.strip(),
    }
```

**Validation Points:**
- ✅ Handles missing `data` key gracefully
- ✅ Handles missing `key` or `message` objects
- ✅ Supports multiple message types (text, extended text, image caption)
- ✅ Strips whitespace from messages
- ⚠️ No message length validation
- ⚠️ No content sanitization

---

## Error Handling & Safe Fallbacks

### AI Response Fallbacks

When AI generation fails, the bot provides a safe fallback response.

```python
DEFAULT_SAFE_RESPONSE = (
    'Nao consegui localizar base suficiente para responder com seguranca agora. '
    'Reformule sua pergunta indicando tema da CLT (ex.: ferias, rescisao, horas extras).'
)

try:
    ai_result = conversational_rag_chain.invoke(
        input={'input': full_message},
        config={'configurable': {'session_id': chat_id}},
    )
    ai_response = (ai_result.get('answer') or '').strip() or DEFAULT_SAFE_RESPONSE
except Exception as chain_error:
    logger.exception('Erro ao gerar resposta para %s: %s', chat_id, chain_error)
    ai_response = DEFAULT_SAFE_RESPONSE
```

**Fallback Scenarios:**
- LLM API timeout or error
- Empty response from LLM
- RAG retrieval failure
- Chain execution error

### HTTP Request Error Handling

```python
try:
    response = requests.post(url=url, json=payload, headers=headers)
    
    if response.status_code == 200:
        logger.info(f"Message sent successfully to {number}")
    else:
        logger.warning(f"Unexpected response status {response.status_code} for {number}")
    
    return response

except requests.exceptions.RequestException as e:
    logger.error(f"Failed to send message to {number}: {str(e)}")
    return None
```

**Handled Errors:**
- Network timeouts
- Connection refused
- DNS resolution failure
- SSL certificate errors
- Invalid responses

---

## Network Security

### Docker Network Isolation

All services communicate within a private Docker network.

```mermaid
graph TB
    subgraph Docker Network: Private
        Bot[Bot:8000]
        EvoAPI[EvolutionAPI:8080]
        Postgres[PostgreSQL:5432]
        Redis[Redis:6379]
    end
    
    subgraph External
        User[WhatsApp User]
        OpenAI[OpenAI API]
    end
    
    User -->|WhatsApp| EvoAPI
    EvoAPI -->|Internal HTTP| Bot
    Bot -->|HTTPS| OpenAI
    Bot -->|Internal| Redis
    EvoAPI -->|Internal| Postgres
```

**Network Security:**
- ✅ Internal services not exposed to host machine (except mapped ports)
- ✅ Inter-service communication isolated
- ✅ External API calls use HTTPS
- ⚠️ Ports 8000, 8080, 5432, 6379 exposed to host (for development)

### Port Exposure

| Port | Service | Exposure | Risk |
|------|---------|----------|------|
| 8000 | Bot (FastAPI) | Host | Medium (webhook endpoint) |
| 8080 | EvolutionAPI | Host | High (management UI) |
| 5432 | PostgreSQL | Host | Medium (database) |
| 6379 | Redis | Host | Low (cache) |

**Production Recommendations:**
- Remove port mappings for internal services
- Use Docker networks without host exposure
- Add reverse proxy with TLS termination

```yaml
# Production docker-compose.yml
services:
  bot:
    ports:
      - "8000:8000"  # Keep only webhook endpoint
  
  evolution-api:
    ports: []  # Remove host exposure
    # Access via Docker network only
```

---

## Data Protection

### User Data

| Data Type | Storage | Retention | Protection |
|-----------|---------|-----------|------------|
| WhatsApp messages | Redis (buffer) | 300 seconds (TTL) | Internal network |
| Chat history | Redis | No TTL (persistent) | Internal network |
| User phone numbers | Runtime only | Session duration | Not persisted |
| AI responses | Not stored | N/A | N/A |

### RAG Documents

| Data Type | Storage | Access | Protection |
|-----------|---------|--------|------------|
| PDF documents | `rag_files/` | Bot container | Volume mount |
| Processed documents | `rag_files/processed/` | Bot container | Volume mount |
| Vector embeddings | `vectorstore/` | Bot container | Volume mount |

### Recommendations

- ✅ Don't store user messages beyond buffer TTL
- ✅ Don't log sensitive information
- ✅ Use `.gitignore` to exclude secrets
- ⚠️ Add encryption for stored data (production)
- ⚠️ Implement data retention policies

---

## Security Checklist

### Pre-Deployment Checklist

- [ ] `.env` file created and not committed to git
- [ ] API keys rotated before production use
- [ ] EvolutionAPI webhook URL uses internal Docker address
- [ ] Group chat filtering enabled (`@g.us` check)
- [ ] Event filtering enabled (only `MESSAGES_UPSERT`)
- [ ] Error handling includes safe fallbacks
- [ ] Logs don't expose sensitive information

### Production Hardening

- [ ] Remove unnecessary port exposures in `docker-compose.yml`
- [ ] Add reverse proxy with TLS (nginx/traefik)
- [ ] Enable Redis authentication (`requirepass`)
- [ ] Add webhook signature validation
- [ ] Implement rate limiting
- [ ] Enable HTTPS for all external communications
- [ ] Set up monitoring and alerting
- [ ] Regular security audits
- [ ] API key rotation schedule
- [ ] Backup and recovery procedures

---

## Known Security Limitations

### Current Limitations

| Issue | Impact | Workaround | Priority |
|-------|--------|------------|----------|
| No webhook authentication | Medium | Network isolation | High |
| No rate limiting | Medium | Monitor usage | High |
| No Redis authentication | Low | Internal network | Medium |
| No TLS for internal services | Low | Internal network | Medium |
| No input sanitization | Low | Trust EvolutionAPI | Low |
| No audit logging | Medium | Add structured logging | Medium |

### Planned Improvements (Roadmap)

```python
# Future: Webhook signature validation
@app.post('/webhook')
async def webhook(request: Request):
    signature = request.headers.get('X-Evolution-Signature')
    if not verify_signature(signature, await request.body()):
        return {'status': 'error', 'detail': 'Invalid signature'}
```

```python
# Future: Rate limiting
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)

@app.post('/webhook')
@limiter.limit("100/minute")
async def webhook(request: Request):
    pass
```

---

## Incident Response

### API Key Compromise

**Scenario**: API key leaked in logs or git history

**Response:**
1. Immediately rotate the compromised key
2. Check EvolutionAPI/OpenAI/Groq for unauthorized usage
3. Review git history and remove exposed keys
4. Update `.env` with new key
5. Restart services

### Unauthorized Webhook Access

**Scenario**: Unauthorized access to `/webhook` endpoint

**Response:**
1. Check bot logs for suspicious activity
2. Add IP whitelisting or authentication
3. Implement rate limiting
4. Monitor for abuse

### Data Breach

**Scenario**: User data exposed

**Response:**
1. Identify breach source
2. Contain and patch vulnerability
3. Notify affected users (if applicable)
4. Review and strengthen security

---

## Compliance Notes

### LGPD (Brazilian General Data Protection Law)

The project handles personal data (WhatsApp phone numbers, messages):

- ✅ Minimal data retention (messages buffered for 300s only)
- ✅ No explicit user data storage beyond session
- ⚠️ Add privacy policy documentation
- ⚠️ Implement user data deletion requests
- ⚠️ Add consent mechanism (if required)

### Best Practices

- Document data retention policies
- Implement user data export/deletion
- Add privacy notice to bot responses
- Maintain audit logs

---

## Next Steps

→ [Development Guide](development.md) - Development workflow
→ [Deployment Guide](deployment.md) - Production deployment
→ [Testing Guide](testing.md) - Testing strategies
