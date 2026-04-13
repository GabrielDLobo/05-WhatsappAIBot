# Testing

This document outlines testing strategies, procedures, and best practices for the WhatsApp AI Bot project.

## Testing Overview

### Current Testing State

⚠️ **Note**: The project currently has **no automated test suite**. This document provides:
- Manual testing procedures
- Recommended test structure for future implementation
- Testing patterns and examples

### Testing Levels

```mermaid
flowchart TD
    A[Unit Tests] --> B[Integration Tests]
    B --> C[End-to-End Tests]
    C --> D[Performance Tests]
    D --> E[Security Tests]
    
    style A fill:#e8f5e9
    style B fill:#fff9c4
    style C fill:#ffe0b2
    style D fill:#f3e5f5
    style E fill:#ffcdd2
```

| Level | Scope | Status | Priority |
|-------|-------|--------|----------|
| Unit Tests | Individual functions | ❌ Not implemented | High |
| Integration Tests | Module interactions | ❌ Not implemented | High |
| End-to-End Tests | Full system workflow | ❌ Not implemented | Medium |
| Performance Tests | Load and stress | ❌ Not implemented | Low |
| Security Tests | Vulnerability scanning | ❌ Not implemented | Medium |

---

## Manual Testing Procedures

### Test Environment Setup

```bash
# Ensure all services are running
docker compose up -d

# Verify services
docker compose ps

# Clear previous test data
docker exec -it redis redis-cli FLUSHALL
```

---

### 1. Webhook Endpoint Testing

#### Test 1.1: Valid MESSAGES_UPSERT Event

**Purpose**: Verify webhook processes valid messages correctly.

**Test Data:**
```json
{
  "event": "MESSAGES_UPSERT",
  "data": {
    "key": {
      "remoteJid": "5511999999999@s.whatsapp.net",
      "fromMe": false
    },
    "message": {
      "conversation": "Quantos dias de férias eu tenho direito?"
    }
  }
}
```

**Steps:**
```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "event": "MESSAGES_UPSERT",
    "data": {
      "key": {"remoteJid": "5511999999999@s.whatsapp.net"},
      "message": {"conversation": "Quantos dias de férias eu tenho direito?"}
    }
  }'
```

**Expected Result:**
```json
{
  "status": "ok",
  "chat_id": "5511999999999@s.whatsapp.net",
  "message_received": true
}
```

**Verification:**
```bash
# Check bot logs
docker compose logs bot | grep "Mensagem recebida"

# Check Redis buffer
docker exec -it redis redis-cli LRANGE "5511999999999@s.whatsapp.net_msg_buffer" 0 -1
```

**Status**: [ ] Pass / [ ] Fail

---

#### Test 1.2: Unsupported Event

**Purpose**: Verify unsupported events are ignored gracefully.

**Test Data:**
```json
{
  "event": "CONTACTS_UPSERT",
  "data": {}
}
```

**Steps:**
```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{"event": "CONTACTS_UPSERT", "data": {}}'
```

**Expected Result:**
```json
{
  "status": "ignored",
  "reason": "event_not_supported:CONTACTS_UPSERT"
}
```

**Status**: [ ] Pass / [ ] Fail

---

#### Test 1.3: Group Chat Message

**Purpose**: Verify group messages are filtered out.

**Test Data:**
```json
{
  "event": "MESSAGES_UPSERT",
  "data": {
    "key": {
      "remoteJid": "123456789@g.us"
    },
    "message": {
      "conversation": "Test message in group"
    }
  }
}
```

**Steps:**
```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "event": "MESSAGES_UPSERT",
    "data": {
      "key": {"remoteJid": "123456789@g.us"},
      "message": {"conversation": "Test message in group"}
    }
  }'
```

**Expected Result:**
```json
{
  "status": "ok",
  "chat_id": "123456789@g.us",
  "message_received": true
}
```

**Verification:**
```bash
# Buffer should be empty
docker exec -it redis redis-cli LRANGE "123456789@g.us_msg_buffer" 0 -1
# Expected: (empty list or set)
```

**Status**: [ ] Pass / [ ] Fail

---

#### Test 1.4: Empty Message

**Purpose**: Verify empty messages are handled.

**Test Data:**
```json
{
  "event": "MESSAGES_UPSERT",
  "data": {
    "key": {
      "remoteJid": "5511999999999@s.whatsapp.net"
    },
    "message": {
      "conversation": ""
    }
  }
}
```

**Expected Result:**
```json
{
  "status": "ok",
  "chat_id": "5511999999999@s.whatsapp.net",
  "message_received": false
}
```

**Status**: [ ] Pass / [ ] Fail

---

### 2. Message Buffer Testing

#### Test 2.1: Debounce Mechanism

**Purpose**: Verify messages are aggregated within debounce window.

**Steps:**
```bash
# Send message 1
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{"event": "MESSAGES_UPSERT", "data": {"key": {"remoteJid": "5511999999999@s.whatsapp.net"}, "message": {"conversation": "Message 1"}}}'

# Wait 2 seconds
sleep 2

# Send message 2
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{"event": "MESSAGES_UPSERT", "data": {"key": {"remoteJid": "5511999999999@s.whatsapp.net"}, "message": {"conversation": "Message 2"}}}'

# Check buffer immediately
docker exec -it redis redis-cli LRANGE "5511999999999@s.whatsapp.net_msg_buffer" 0 -1
```

**Expected Result:**
```
1) "Message 1"
2) "Message 2"
```

**Wait for debounce (10 seconds):**
```bash
sleep 12

# Check buffer after debounce
docker exec -it redis redis-cli LRANGE "5511999999999@s.whatsapp.net_msg_buffer" 0 -1
```

**Expected Result:**
```
(empty list or set)
```

**Status**: [ ] Pass / [ ] Fail

---

#### Test 2.2: Buffer TTL Expiration

**Purpose**: Verify buffers expire after TTL.

**Steps:**
```bash
# Send message
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{"event": "MESSAGES_UPSERT", "data": {"key": {"remoteJid": "5511999999999@s.whatsapp.net"}, "message": {"conversation": "Test"}}}'

# Check TTL
docker exec -it redis redis-cli TTL "5511999999999@s.whatsapp.net_msg_buffer"
```

**Expected Result:**
```
(integer) 290  # Should be close to 300 seconds (BUFFER_TTL)
```

**Status**: [ ] Pass / [ ] Fail

---

### 3. RAG System Testing

#### Test 3.1: Document Loading

**Purpose**: Verify documents are loaded and indexed.

**Steps:**
```bash
# Add test document
echo "Art. 129. Todo empregado terá direito a férias anuais de 30 dias." > rag_files/test_clt.txt

# Rebuild container
docker compose up --build

# Check logs for document loading
docker compose logs bot | grep -i "loaded\|document"
```

**Expected Result:**
- Document loaded successfully
- Moved to `rag_files/processed/`

**Verification:**
```bash
ls rag_files/processed/
# Should show: test_clt.txt
```

**Status**: [ ] Pass / [ ] Fail

---

#### Test 3.2: Document Retrieval

**Purpose**: Verify relevant documents are retrieved for queries.

**Steps:**
1. Ensure test document from Test 3.1 is loaded
2. Send WhatsApp message: "Quantos dias de férias?"
3. Check bot logs for retrieval

**Expected Result:**
- Response mentions Art. 129
- Response cites 30 days

**Status**: [ ] Pass / [ ] Fail

---

### 4. AI Response Testing

#### Test 4.1: Valid CLT Question

**Purpose**: Verify AI generates accurate response.

**Steps:**
1. Send message: "Como funciona a rescisão sem justa causa?"
2. Wait for response (10-15 seconds)
3. Verify response quality

**Expected Result:**
- Response in Portuguese
- Cites relevant CLT articles
- Structured format (triage, summary, legal basis, next steps)
- Includes disclaimer

**Status**: [ ] Pass / [ ] Fail

---

#### Test 4.2: Out-of-Scope Question

**Purpose**: Verify AI handles questions outside CLT scope.

**Steps:**
1. Send message: "What is the capital of France?"
2. Wait for response

**Expected Result:**
- Safe fallback response or
- Explicit statement of limitation
- Recommendation to reformulate question

**Status**: [ ] Pass / [ ] Fail

---

#### Test 4.3: Conversation Context

**Purpose**: Verify AI maintains conversation context.

**Steps:**
1. Message 1: "Quais são meus direitos sobre férias?"
2. Wait for response
3. Message 2: "E se eu for demitido?"
4. Wait for response

**Expected Result:**
- Second response understands context (termination + vacation)
- Mentions accrued vacation payout on termination

**Status**: [ ] Pass / [ ] Fail

---

### 5. EvolutionAPI Integration Testing

#### Test 5.1: Send Message

**Purpose**: Verify bot can send messages via EvolutionAPI.

**Steps:**
```bash
# Test directly with curl
curl -X POST http://localhost:8080/message/sendText/YOUR_INSTANCE_NAME \
  -H "apikey: YOUR_AUTH_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "number": "5511999999999",
    "text": "Test message from bot"
  }'
```

**Expected Result:**
```json
{
  "status": "success",
  "message": "Message sent"
}
```

**Status**: [ ] Pass / [ ] Fail

---

## Recommended Automated Test Structure

### Unit Tests (Future Implementation)

#### Test File: `test_app.py`

```python
import pytest
from fastapi.testclient import TestClient
from app import app, _extract_message

client = TestClient(app)

class TestExtractMessage:
    """Test message extraction from EvolutionAPI payloads."""
    
    def test_extract_conversation_message(self):
        """Test extraction of simple conversation."""
        data = {
            'data': {
                'key': {'remoteJid': '5511999999999@s.whatsapp.net'},
                'message': {'conversation': 'Hello'}
            }
        }
        result = _extract_message(data)
        assert result['chat_id'] == '5511999999999@s.whatsapp.net'
        assert result['message'] == 'Hello'
    
    def test_extract_extended_text_message(self):
        """Test extraction of extended text (reply)."""
        data = {
            'data': {
                'key': {'remoteJid': '5511999999999@s.whatsapp.net'},
                'message': {'extendedTextMessage': {'text': 'Reply text'}}
            }
        }
        result = _extract_message(data)
        assert result['message'] == 'Reply text'
    
    def test_extract_image_caption(self):
        """Test extraction of image caption."""
        data = {
            'data': {
                'key': {'remoteJid': '5511999999999@s.whatsapp.net'},
                'message': {'imageMessage': {'caption': 'Image caption'}}
            }
        }
        result = _extract_message(data)
        assert result['message'] == 'Image caption'
    
    def test_extract_missing_data(self):
        """Test handling of missing data."""
        data = {}
        result = _extract_message(data)
        assert result['chat_id'] is None
        assert result['message'] == ''

class TestWebhookEndpoint:
    """Test webhook endpoint behavior."""
    
    def test_valid_message(self):
        """Test valid MESSAGES_UPSERT event."""
        response = client.post('/webhook', json={
            'event': 'MESSAGES_UPSERT',
            'data': {
                'key': {'remoteJid': '5511999999999@s.whatsapp.net'},
                'message': {'conversation': 'Test'}
            }
        })
        assert response.status_code == 200
        assert response.json()['status'] == 'ok'
        assert response.json()['message_received'] is True
    
    def test_ignored_event(self):
        """Test unsupported event is ignored."""
        response = client.post('/webhook', json={
            'event': 'CONTACTS_UPSERT',
            'data': {}
        })
        assert response.status_code == 200
        assert response.json()['status'] == 'ignored'
    
    def test_invalid_json(self):
        """Test invalid JSON handling."""
        response = client.post('/webhook', content=b'invalid json')
        assert response.status_code == 422  # FastAPI validation error
```

---

#### Test File: `test_config.py`

```python
import pytest
from unittest.mock import patch
from config import _to_float, _to_int

class TestTypeConversion:
    """Test environment variable type conversion."""
    
    def test_to_float_valid(self):
        """Test valid float conversion."""
        assert _to_float('0.5', 0.0) == 0.5
        assert _to_float('10', 0.0) == 10.0
    
    def test_to_float_invalid(self):
        """Test invalid float returns default."""
        assert _to_float('invalid', 0.0) == 0.0
        assert _to_float(None, 1.0) == 1.0
    
    def test_to_int_valid(self):
        """Test valid int conversion."""
        assert _to_int('300', 0) == 300
        assert _to_int('10', 0) == 10
    
    def test_to_int_invalid(self):
        """Test invalid int returns default."""
        assert _to_int('invalid', 0) == 0
        assert _to_int('10.5', 0) == 0  # Float string to int fails
```

---

#### Test File: `test_vectorstore.py`

```python
import pytest
from vectorstore import _extract_doc_metadata

class TestDocumentMetadata:
    """Test metadata extraction from filenames."""
    
    def test_ferias_theme(self):
        """Test vacation theme detection."""
        metadata = _extract_doc_metadata('clt_ferias.pdf')
        assert metadata['tema'] == 'ferias'
    
    def test_rescisao_theme(self):
        """Test termination theme detection."""
        metadata = _extract_doc_metadata('rescisao_trabalho.pdf')
        assert metadata['tema'] == 'rescisao'
    
    def test_jornada_theme(self):
        """Test working hours theme detection."""
        metadata = _extract_doc_metadata('jornada_horas.pdf')
        assert metadata['tema'] == 'jornada'
    
    def test_default_theme(self):
        """Test default theme."""
        metadata = _extract_doc_metadata('document.pdf')
        assert metadata['tema'] == 'geral'
    
    def test_metadata_fields(self):
        """Test metadata contains all required fields."""
        metadata = _extract_doc_metadata('test.pdf')
        assert 'fonte' in metadata
        assert 'tema' in metadata
        assert 'arquivo' in metadata
        assert metadata['fonte'] == 'base_local_rag'
```

---

### Integration Tests (Future)

#### Test File: `test_chains.py`

```python
import pytest
from unittest.mock import Mock, patch
from chains import get_rag_chain, get_conversational_rag_chain

class TestRAGChain:
    """Test RAG chain construction."""
    
    @patch('chains._get_chat_model')
    @patch('chains.get_vectorstore')
    def test_get_rag_chain_returns_chain(self, mock_vectorstore, mock_chat_model):
        """Test RAG chain is created successfully."""
        mock_chat_model.return_value = Mock()
        mock_vectorstore.return_value = Mock()
        
        chain = get_rag_chain()
        assert chain is not None
    
    def test_conversational_rag_chain_has_memory(self):
        """Test conversational chain includes memory."""
        chain = get_conversational_rag_chain()
        assert chain is not None
        # Verify it has session history configured
```

---

### Running Tests

#### Install Test Dependencies

```bash
pip install pytest pytest-asyncio pytest-mock
```

#### Run All Tests

```bash
pytest
```

#### Run Specific Test File

```bash
pytest test_app.py -v
```

#### Run with Coverage

```bash
pip install pytest-cov
pytest --cov=. --cov-report=html
```

#### Run Tests in Docker

```bash
docker compose run bot pytest
```

---

## Performance Testing

### Load Testing Webhook Endpoint

```bash
# Install Apache Bench (usually pre-installed)
# Ubuntu: sudo apt install apache2-utils
# Windows: Use Docker image

# Send 100 requests with 10 concurrent
ab -n 100 -c 10 -p webhook_payload.json -T application/json http://localhost:8000/webhook
```

**Expected Results:**
- Response time < 100ms for webhook endpoint
- No failed requests
- Proper handling under load

### Monitor Resource Usage

```bash
# Monitor Docker resources
docker stats

# Check Redis memory usage
docker exec -it redis redis-cli INFO memory

# Check PostgreSQL connections
docker exec -it postgres psql -U postgres -c "SELECT count(*) FROM pg_stat_activity;"
```

---

## Test Checklist

### Pre-Deployment Testing

- [ ] All manual tests passed
- [ ] Webhook endpoint responds correctly
- [ ] Message buffering works with debounce
- [ ] RAG documents loaded successfully
- [ ] AI responses are accurate and cite sources
- [ ] EvolutionAPI integration working
- [ ] Conversation context maintained
- [ ] Safe fallbacks trigger correctly
- [ ] No errors in logs
- [ ] Redis TTLs set correctly

### Regression Testing (After Changes)

- [ ] Re-run all manual tests
- [ ] Verify no breaking changes
- [ ] Check new feature works correctly
- [ ] Ensure backward compatibility
- [ ] Update documentation if needed

---

## Continuous Integration (Future)

### GitHub Actions Workflow

**File**: `.github/workflows/test.yml`

```yaml
name: Tests

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      redis:
        image: redis:latest
        ports:
          - 6379:6379
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.13'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: |
        pytest --cov=. --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
```

---

## Next Steps

→ [Deployment Guide](deployment.md) - Production deployment procedures
→ [Contributing Guide](contributing.md) - How to contribute to the project
→ [Development Guide](development.md) - Development workflows
