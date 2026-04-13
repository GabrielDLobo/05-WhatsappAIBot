# API Endpoints

This document describes all HTTP endpoints available in the WhatsApp AI Bot project.

## Overview

The project exposes a minimal REST API surface for receiving WhatsApp messages via webhook. All communication with WhatsApp users happens through EvolutionAPI's external API.

### Base URL

```
http://localhost:8000
```

### API Documentation

FastAPI provides automatic interactive documentation:

| Interface | URL | Description |
|-----------|-----|-------------|
| Swagger UI | `http://localhost:8000/docs` | Interactive API documentation |
| ReDoc | `http://localhost:8000/redoc` | Alternative documentation view |
| OpenAPI JSON | `http://localhost:8000/openapi.json` | OpenAPI 3.0 specification |

---

## Endpoints

### POST `/webhook`

**Purpose**: Receive WhatsApp message events from EvolutionAPI.

This is the primary endpoint that processes incoming WhatsApp messages. EvolutionAPI sends HTTP POST requests to this endpoint when new messages are received.

#### Request

**Method**: `POST`

**Content-Type**: `application/json`

**Headers:**
```
Content-Type: application/json
```

**Query Parameters**: None

**Request Body:**

The endpoint accepts EvolutionAPI event payloads. The most important event is `MESSAGES_UPSERT`.

**Example - MESSAGES_UPSERT Event:**
```json
{
  "event": "MESSAGES_UPSERT",
  "data": {
    "key": {
      "remoteJid": "5511999999999@s.whatsapp.net",
      "fromMe": false,
      "id": "BAE5F5E7D0A5B3C1"
    },
    "message": {
      "conversation": "Quantos dias de férias eu tenho direito?"
    },
    "contextInfo": {
      "participant": "5511999999999@s.whatsapp.net"
    }
  }
}
```

**Supported Message Types:**

| Message Type | JSON Path | Example |
|--------------|-----------|---------|
| Text message | `message.conversation` | `"Hello"` |
| Extended text | `message.extendedTextMessage.text` | Reply to a message |
| Image with caption | `message.imageMessage.caption` | Image with text |

**Example - Extended Text Message:**
```json
{
  "event": "MESSAGES_UPSERT",
  "data": {
    "key": {
      "remoteJid": "5511999999999@s.whatsapp.net"
    },
    "message": {
      "extendedTextMessage": {
        "text": "What about vacation rights?"
      }
    }
  }
}
```

**Example - Image with Caption:**
```json
{
  "event": "MESSAGES_UPSERT",
  "data": {
    "key": {
      "remoteJid": "5511999999999@s.whatsapp.net"
    },
    "message": {
      "imageMessage": {
        "caption": "Is this document related to CLT?"
      }
    }
  }
}
```

#### Response

**Success Response (200 OK):**
```json
{
  "status": "ok",
  "chat_id": "5511999999999@s.whatsapp.net",
  "message_received": true
}
```

**Ignored Event Response (200 OK):**
```json
{
  "status": "ignored",
  "reason": "event_not_supported:MESSAGE_REACTION"
}
```

**Error Response (200 OK):**
```json
{
  "status": "error",
  "detail": "Error description here"
}
```

#### Behavior

**Message Processing Flow:**

```mermaid
flowchart TD
    A[POST /webhook] --> B{Event Type?}
    B -->|MESSAGES_UPSERT| C[Extract Message]
    B -->|Other Event| D[Return Ignored]
    C --> E{Has chat_id and message?}
    E -->|No| F[Return OK]
    E -->|Yes| G{Is Group Chat?}
    G -->|Yes @g.us| F
    G -->|No| H[Buffer Message]
    H --> I[Return OK]
```

**Processing Steps:**

1. **Parse Request**: Extract JSON payload from POST request
2. **Filter Event**: Only process `MESSAGES_UPSERT` events
3. **Extract Message**: Get `chat_id` and message text from payload
4. **Filter Groups**: Skip messages from group chats (`@g.us`)
5. **Buffer Message**: Add to Redis buffer for debounce processing
6. **Return Response**: Acknowledge receipt

**Important Notes:**

- ✅ Only individual chats are processed (groups are ignored)
- ✅ Empty messages are ignored
- ✅ All responses return HTTP 200 (even errors)
- ✅ Message processing is asynchronous (debounced)
- ✅ AI response is sent back via EvolutionAPI, not returned in webhook response

#### cURL Example

```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "event": "MESSAGES_UPSERT",
    "data": {
      "key": {
        "remoteJid": "5511999999999@s.whatsapp.net"
      },
      "message": {
        "conversation": "Como funciona a rescisão sem justa causa?"
      }
    }
  }'
```

**Expected Response:**
```json
{
  "status": "ok",
  "chat_id": "5511999999999@s.whatsapp.net",
  "message_received": true
}
```

#### Python Example

```python
import requests

url = "http://localhost:8000/webhook"
payload = {
    "event": "MESSAGES_UPSERT",
    "data": {
        "key": {
            "remoteJid": "5511999999999@s.whatsapp.net"
        },
        "message": {
            "conversation": "Quantos dias de férias eu tenho direito?"
        }
    }
}

response = requests.post(url, json=payload)
print(response.json())
# {'status': 'ok', 'chat_id': '5511999999999@s.whatsapp.net', 'message_received': True}
```

---

## EvolutionAPI Outbound Calls

While not endpoints in the bot, the bot makes outbound HTTP calls to EvolutionAPI:

### POST `{EVOLUTION_API_URL}/message/sendText/{EVOLUTION_INSTANCE_NAME}`

**Purpose**: Send AI-generated response back to WhatsApp user.

**Called From**: `message_buffer.py` → `send_whatsapp_message()`

**Headers:**
```
apikey: {AUTHENTICATION_API_KEY}
Content-Type: application/json
```

**Request Body:**
```json
{
  "number": "5511999999999",
  "text": "De acordo com o Art. 129 da CLT, todo empregado terá direito a férias anuais de 30 dias..."
}
```

**Response:**
- `200 OK`: Message sent successfully
- Other status codes: Logged as warning

**Error Handling:**
- Network errors are caught and logged
- Returns `None` on failure
- Does not retry failed sends

---

## Internal Service Endpoints

These endpoints are exposed by supporting services in the Docker Compose stack:

### EvolutionAPI Manager

| URL | Purpose |
|-----|---------|
| `http://localhost:8080/manager` | Web UI for managing WhatsApp instances |
| `http://localhost:8080` | EvolutionAPI base URL |

### EvolutionAPI Internal API

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/instance/create` | Create new WhatsApp instance |
| POST | `/instance/connect` | Get QR code for connection |
| GET | `/instance/instances` | List all instances |
| POST | `/webhook/set` | Configure webhook URL |
| POST | `/message/sendText/{instance}` | Send text message |

> Refer to [EvolutionAPI Documentation](https://doc.evolution-api.com/) for complete API reference.

### PostgreSQL

| Port | Protocol | Purpose |
|------|----------|---------|
| 5432 | PostgreSQL | EvolutionAPI database |

### Redis

| Port | Protocol | Purpose |
|------|----------|---------|
| 6379 | Redis | Message buffering and chat history |

---

## Response Format Standards

### Success Response Schema

```json
{
  "status": "string (enum: 'ok')",
  "chat_id": "string (optional)",
  "message_received": "boolean (optional)"
}
```

### Error Response Schema

```json
{
  "status": "string (enum: 'error')",
  "detail": "string"
}
```

### Ignored Event Schema

```json
{
  "status": "string (enum: 'ignored')",
  "reason": "string"
}
```

---

## Event Types

### Supported Events

| Event | Status | Description |
|-------|--------|-------------|
| `MESSAGES_UPSERT` | ✅ Supported | New or updated messages |

### Unsupported Events

| Event | Status | Reason |
|-------|--------|--------|
| `MESSAGES_DELETE` | ❌ Ignored | Not implemented |
| `CONTACTS_UPSERT` | ❌ Ignored | Not needed |
| `CHATS_UPSERT` | ❌ Ignored | Not needed |
| `MESSAGE_REACTION` | ❌ Ignored | Not supported |
| `CALL` | ❌ Ignored | Voice calls not supported |

---

## Security Considerations

### Authentication

**Current State**: The webhook endpoint has **no authentication**.

**Reason**: EvolutionAPI calls the webhook from within the Docker network, and the port is not exposed publicly.

**Recommendations for Production:**

1. **Add API Key Validation:**
```python
@app.post('/webhook')
async def webhook(request: Request):
    api_key = request.headers.get('X-API-Key')
    if api_key != EXPECTED_WEBHOOK_KEY:
        return {'status': 'error', 'detail': 'Unauthorized'}
```

2. **IP Whitelisting:**
   - Only accept requests from EvolutionAPI container IP
   - Configure firewall rules

3. **Rate Limiting:**
   - Implement request rate limiting
   - Prevent abuse if endpoint is exposed

### Input Validation

The endpoint performs basic validation:

```python
# Extract and validate
chat_id = extracted['chat_id']
message = extracted['message']

# Filter groups
if '@g.us' not in chat_id:
    # Process message
```

**Limitations:**
- No message length validation
- No content sanitization
- No rate limiting per chat_id

---

## Testing Endpoints

### Using FastAPI TestClient

```python
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_webhook_success():
    response = client.post('/webhook', json={
        'event': 'MESSAGES_UPSERT',
        'data': {
            'key': {'remoteJid': '5511999999999@s.whatsapp.net'},
            'message': {'conversation': 'Hello'}
        }
    })
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'

def test_webhook_ignored_event():
    response = client.post('/webhook', json={
        'event': 'CONTACTS_UPSERT',
        'data': {}
    })
    assert response.status_code == 200
    assert response.json()['status'] == 'ignored'
```

### Manual Testing

```bash
# Test with curl
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{"event": "MESSAGES_UPSERT", "data": {"key": {"remoteJid": "5511999999999@s.whatsapp.net"}, "message": {"conversation": "Test"}}}'

# Expected: {"status":"ok","chat_id":"5511999999999@s.whatsapp.net","message_received":true}
```

---

## Future Endpoints (Roadmap)

These endpoints are planned for future versions:

| Method | Endpoint | Purpose | Status |
|--------|----------|---------|--------|
| GET | `/health` | Health check | 📋 Planned |
| GET | `/status` | Bot status and metrics | 📋 Planned |
| POST | `/admin/reindex` | Trigger RAG reindexing | 📋 Planned |
| GET | `/metrics` | Prometheus metrics | 📋 Planned |
| POST | `/webhook` | Add webhook signature validation | 🔒 Security |
| GET | `/sessions/{chat_id}/history` | Get conversation history | 📋 Planned |

---

## Troubleshooting

### Endpoint Not Responding

**Check:**
```bash
# Is bot running?
docker compose ps

# Check logs
docker compose logs bot

# Test endpoint
curl http://localhost:8000/docs
```

### Webhook Not Receiving Events

**Verify:**
1. EvolutionAPI webhook URL is `http://bot:8000/webhook` (not localhost)
2. `MESSAGES_UPSERT` event is enabled in EvolutionAPI Manager
3. `EVOLUTION_INSTANCE_NAME` matches exactly
4. Check EvolutionAPI logs for webhook delivery errors

### Error Responses

**Common Errors:**

| Error | Cause | Solution |
|-------|-------|----------|
| `Connection refused` | Bot not running | `docker compose up -d` |
| `405 Method Not Allowed` | Wrong HTTP method | Use POST, not GET |
| `422 Unprocessable Entity` | Invalid JSON | Check request body format |
| `500 Internal Server Error` | Application error | Check bot logs |

---

## Next Steps

→ [System Modeling](system-modeling.md) - Architecture and flow diagrams
→ [Authentication & Security](authentication-security.md) - Security measures
