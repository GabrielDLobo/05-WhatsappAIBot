# System Modeling

This document provides comprehensive diagrams modeling the WhatsApp AI Bot system architecture, data models, and flows.

## Entity Relationship Diagram (ERD)

### Data Models

The system uses several data stores. This ERD shows the logical relationships between entities.

```mermaid
erDiagram
    WHATSAPP_USER {
        string phone_number PK
        string remote_jid "5511999999999@s.whatsapp.net"
        timestamp last_message_at
    }

    CHAT_SESSION {
        string session_id PK "chat_id"
        timestamp created_at
        timestamp updated_at
    }

    MESSAGE {
        string message_id PK
        string session_id FK
        string content
        string role "user or assistant"
        timestamp created_at
    }

    RAG_DOCUMENT {
        string file_id PK
        string filename
        string theme "ferias, rescisao, jornada, geral"
        string source "base_local_rag"
        int chunk_count
        timestamp processed_at
    }

    DOCUMENT_CHUNK {
        string chunk_id PK
        string file_id FK
        string content
        string embedding "vector[dimension]"
        int chunk_index
    }

    BUFFER_QUEUE {
        string buffer_id PK "chat_id + suffix"
        string session_id FK
        string messages "array of strings"
        int ttl_seconds
        timestamp expires_at
    }

    EVOLUTION_INSTANCE {
        string instance_name PK
        string api_key
        string status "connected, disconnected"
        string webhook_url
        timestamp connected_at
    }

    WHATSAPP_USER ||--o{ CHAT_SESSION : "has"
    CHAT_SESSION ||--o{ MESSAGE : "contains"
    CHAT_SESSION ||--o| BUFFER_QUEUE : "uses"
    RAG_DOCUMENT ||--o{ DOCUMENT_CHUNK : "split into"
    EVOLUTION_INSTANCE ||--o{ CHAT_SESSION : "manages"
```

### Data Store Mapping

| Logical Entity | Physical Storage | Location |
|---------------|------------------|----------|
| `CHAT_SESSION` | Redis key-value | Redis DB 6 |
| `MESSAGE` | Redis list | Redis DB 6 |
| `BUFFER_QUEUE` | Redis list + TTL | Redis DB 6 |
| `RAG_DOCUMENT` | ChromaDB collection | `vectorstore/` |
| `DOCUMENT_CHUNK` | ChromaDB embeddings | `vectorstore/` |
| `EVOLUTION_INSTANCE` | PostgreSQL | EvolutionAPI DB |
| `WHATSAPP_USER` | Not persisted | Runtime only |

---

## System Architecture Diagram

### High-Level Architecture

```mermaid
graph TB
    subgraph Client Layer
        User[WhatsApp User]
        WhatsApp[WhatsApp Servers]
    end

    subgraph Infrastructure Layer
        subgraph EvolutionAPI Stack
            EvoManager[EvolutionAPI Manager<br/>Port 8080]
            EvoAPI[EvolutionAPI Core]
            Postgres[(PostgreSQL<br/>Port 5432)]
            EvoRedis[(Redis<br/>Port 6379)]
        end
    end

    subgraph Application Layer
        subgraph Bot Stack
            FastAPI[FastAPI App<br/>Port 8000]
            MessageBuffer[Message Buffer]
            RAGChain[RAG Chain]
            Memory[Session Memory]
            VectorStore[Vector Store]
        end
    end

    subgraph External Services
        OpenAI[OpenAI API<br/>gpt-4o-mini]
        Groq[Groq API<br/>LLM Models]
        HuggingFace[HuggingFace<br/>Embedding Models]
    end

    subgraph Data Layer
        RAGFiles[RAG Files<br/>rag_files/]
        VectorData[(ChromaDB<br/>vectorstore/)]
        BotRedis[(Redis<br/>Message Buffer)]
    end

    User <-->|WhatsApp Protocol| WhatsApp
    WhatsApp <-->|Webhook Event| EvoAPI
    EvoAPI <-->|Manage| EvoManager
    EvoAPI -->|Store Data| Postgres
    EvoAPI -->|Cache| EvoRedis
    
    EvoAPI -->|POST /webhook| FastAPI
    FastAPI -->|Buffer| MessageBuffer
    MessageBuffer -->|Store| BotRedis
    MessageBuffer -->|Process| RAGChain
    
    RAGChain -->|Contextualize| Memory
    Memory -->|Get History| BotRedis
    RAGChain -->|Retrieve| VectorStore
    VectorStore -->|Load| RAGFiles
    VectorStore -->|Persist| VectorData
    
    RAGChain -->|Generate| OpenAI
    RAGChain -->|Generate| Groq
    
    OpenAI -.->|Embeddings| HuggingFace
    
    FastAPI -->|Send Reply| EvoAPI
```

### Architecture Layers

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **Client Layer** | WhatsApp User, WhatsApp Servers | User interaction and message transport |
| **Infrastructure Layer** | EvolutionAPI, PostgreSQL, Redis | WhatsApp connectivity and event routing |
| **Application Layer** | FastAPI, Message Buffer, RAG Chain | Business logic and AI orchestration |
| **External Services** | OpenAI, Groq, HuggingFace | LLM inference and embeddings |
| **Data Layer** | RAG Files, ChromaDB, Redis | Persistent storage and knowledge base |

---

## Authentication Flow Diagram

### EvolutionAPI Authentication

This diagram shows how the bot authenticates with EvolutionAPI to send messages.

```mermaid
sequenceDiagram
    participant Bot as Bot (FastAPI)
    participant Config as config.py
    participant EvoAPI as EvolutionAPI
    participant WhatsApp as WhatsApp Network

    Note over Bot,Config: Startup
    Bot->>Config: Load AUTHENTICATION_API_KEY
    Config-->>Bot: Return API key from .env
    
    Bot->>Config: Load EVOLUTION_INSTANCE_NAME
    Config-->>Bot: Return instance name from .env
    
    Bot->>Config: Load EVOLUTION_API_URL
    Config-->>Bot: Return API URL from .env
    
    Note over Bot,WhatsApp: Message Sending Flow
    Bot->>Bot: Generate AI response
    Bot->>Bot: Build HTTP request
    
    Bot->>EvoAPI: POST /message/sendText/{instance}
    Note over Bot,EvoAPI: Headers: apikey={AUTHENTICATION_API_KEY}
    Note over Bot,EvoAPI: Body: {number, text}
    
    EvoAPI->>EvoAPI: Validate API key
    alt Invalid API Key
        EvoAPI-->>Bot: 401 Unauthorized
        Bot->>Bot: Log error
    else Valid API Key
        EvoAPI->>EvoAPI: Verify instance exists
        alt Instance Not Found
            EvoAPI-->>Bot: 404 Not Found
            Bot->>Bot: Log error
        else Instance Found
            EvoAPI->>WhatsApp: Send message via WhatsApp API
            WhatsApp-->>EvoAPI: Message sent
            EvoAPI-->>Bot: 200 OK
            Bot->>Bot: Log success
        end
    end
```

### Authentication Components

| Component | Credential | Storage | Purpose |
|-----------|-----------|---------|---------|
| EvolutionAPI | `AUTHENTICATION_API_KEY` | `.env` file | Authenticate bot to send messages |
| OpenAI | `OPENAI_API_KEY` | `.env` file | Access GPT models |
| Groq | `GROQ_API_KEY` | `.env` file | Access Groq LLM models |
| Redis | `CACHE_REDIS_URI` | `.env` file | Connect to Redis instance |
| PostgreSQL | `DATABASE_CONNECTION_URI` | `.env` file | EvolutionAPI database access |

### Security Notes

- ✅ All credentials stored in environment variables (`.env`)
- ✅ `.env` is excluded from version control (`.gitignore`)
- ✅ API keys transmitted via HTTP headers (internal Docker network only)
- ⚠️ No encryption in transit within Docker network (internal only)
- ⚠️ Webhook endpoint has no authentication (relies on network isolation)

---

## CRUD Flow Diagrams

### Complete CRUD Operations

This section shows all Create, Read, Update, Delete operations across the system.

#### 1. Message Processing CRUD Flow

```mermaid
flowchart TD
    subgraph Create
        A1[User sends WhatsApp message] --> A2[EvolutionAPI receives event]
        A2 --> A3[POST /webhook to Bot]
        A3 --> A4[Extract chat_id and message]
        A4 --> A5[RPUSH to Redis buffer]
    end
    
    subgraph Read
        A5 --> B1[Wait DEBOUNCE_SECONDS]
        B1 --> B2[LRANGE all buffered messages]
        B2 --> B3[Get chat history from Redis]
        B3 --> B4[Retrieve documents from ChromaDB]
    end
    
    subgraph Update
        B4 --> C1[Invoke LLM with context]
        C1 --> C2[Generate AI response]
        C2 --> C3[Send message via EvolutionAPI]
        C3 --> C4[Update chat history in Redis]
    end
    
    subgraph Delete
        C4 --> D1[Delete Redis buffer key]
        D1 --> D2[Buffer expires after TTL]
    end
```

**CRUD Operations:**

| Operation | Data | Storage | Method |
|-----------|------|---------|--------|
| **Create** | Message | Redis | `RPUSH buffer_key message` |
| **Read** | Buffered messages | Redis | `LRANGE buffer_key 0 -1` |
| **Read** | Chat history | Redis | `RedisChatMessageHistory.get()` |
| **Update** | Chat history | Redis | `RedisChatMessageHistory.add_message()` |
| **Delete** | Buffer | Redis | `DEL buffer_key` |

---

#### 2. RAG Document Processing CRUD Flow

```mermaid
flowchart TD
    subgraph Create
        A1[Place PDF/TXT in rag_files/] --> A2[Container startup]
        A2 --> A3[List files in rag_files/]
        A3 --> A4[Load documents with PyPDFLoader/TextLoader]
        A4 --> A5[Extract metadata from filename]
        A5 --> A6[Split into chunks 1000 chars]
        A6 --> A7[Generate embeddings]
        A7 --> A8[Store in ChromaDB]
    end
    
    subgraph Read
        A8 --> B1[User asks question]
        B1 --> B2[Convert question to embedding]
        B2 --> B3[Search ChromaDB top_k=5]
        B3 --> B4[Return relevant chunks]
    end
    
    subgraph Update
        B4 --> C1[Add new documents to rag_files/]
        C1 --> C2[Rebuild containers]
        C2 --> C3[Re-index all documents]
        C3 --> C4[Update ChromaDB]
    end
    
    subgraph Delete
        C4 --> D1[Documents moved to processed/]
        D1 --> D2[Delete vectorstore/ to rebuild]
        D2 --> D3[Remove documents from rag_files/]
    end
```

**CRUD Operations:**

| Operation | Data | Storage | Method |
|-----------|------|---------|--------|
| **Create** | Documents | `rag_files/` | Place files in directory |
| **Create** | Embeddings | ChromaDB | `Chroma.from_documents()` |
| **Read** | Documents | `rag_files/` | `PyPDFLoader.load()` |
| **Read** | Embeddings | ChromaDB | `Chroma.as_retriever().invoke()` |
| **Update** | Documents | `rag_files/` | Add new files and rebuild |
| **Delete** | Documents | `rag_files/processed/` | Move after processing |

---

#### 3. Conversation Memory CRUD Flow

```mermaid
flowchart TD
    subgraph Create
        A1[New chat session] --> A2[Generate session_id from chat_id]
        A2 --> A3[Create RedisChatMessageHistory]
        A3 --> A4[Store in Redis with session_id key]
    end
    
    subgraph Read
        A4 --> B1[User sends follow-up message]
        B1 --> B2[Get session history by session_id]
        B2 --> B3[Load chat history from Redis]
        B3 --> B4[Pass history to LLM for context]
    end
    
    subgraph Update
        B4 --> C1[LLM generates response]
        C1 --> C2[Add user message to history]
        C2 --> C3[Add assistant message to history]
        C3 --> C4[Update Redis with new messages]
    end
    
    subgraph Delete
        C4 --> D1[Session has no explicit TTL]
        D1 --> D2[Manual cleanup required]
        D2 --> D3[DEL session_id key in Redis]
    end
```

**CRUD Operations:**

| Operation | Data | Storage | Method |
|-----------|------|---------|--------|
| **Create** | Session | Redis | `RedisChatMessageHistory(session_id, url)` |
| **Read** | History | Redis | `RedisChatMessageHistory.messages` |
| **Update** | History | Redis | `RedisChatMessageHistory.add_message()` |
| **Delete** | Session | Redis | Manual `DEL` (no auto-expiration) |

---

#### 4. EvolutionAPI Instance CRUD Flow

```mermaid
flowchart TD
    subgraph Create
        A1[Access EvolutionAPI Manager] --> A2[Create new instance]
        A2 --> A3[Set instance name]
        A3 --> A4[Store in PostgreSQL]
        A4 --> A5[Generate QR code]
    end
    
    subgraph Read
        A5 --> B1[User scans QR code]
        B1 --> B2[WhatsApp connects]
        B2 --> B3[Instance status: connected]
        B3 --> B4[Read instance from PostgreSQL]
    end
    
    subgraph Update
        B4 --> C1[Configure webhook URL]
        C1 --> C2[Enable MESSAGES_UPSERT event]
        C2 --> C3[Update instance settings]
        C3 --> C4[Save to PostgreSQL]
    end
    
    subgraph Delete
        C4 --> D1[Delete instance from Manager]
        D1 --> D2[Remove from PostgreSQL]
        D2 --> D3[Disconnect from WhatsApp]
    end
```

**CRUD Operations:**

| Operation | Data | Storage | Method |
|-----------|------|---------|--------|
| **Create** | Instance | PostgreSQL | EvolutionAPI Manager UI |
| **Read** | Instance | PostgreSQL | `GET /instance/instances` |
| **Update** | Webhook | PostgreSQL | `POST /webhook/set` |
| **Delete** | Instance | PostgreSQL | EvolutionAPI Manager UI |

---

## Security Flow Diagram

### End-to-End Security Flow

```mermaid
flowchart TD
    subgraph External Threats
        T1[Unauthorized Access]
        T2[API Key Leakage]
        T3[Message Injection]
        T4[Rate Abuse]
    end
    
    subgraph Security Controls
        S1[Network Isolation<br/>Docker Network]
        S2[Environment Variables<br/>.env File]
        S3[Event Filtering<br/>MESSAGES_UPSERT only]
        S4[Group Chat Filtering<br/>Exclude @g.us]
        S5[Input Validation<br/>Extract & Validate]
        S6[Error Handling<br/>Safe Fallbacks]
        S7[Git Ignore<br/>Exclude Secrets]
    end
    
    subgraph Protected Assets
        P1[LLM API Keys<br/>OpenAI/Groq]
        P2[EvolutionAPI Key<br/>Authentication]
        P3[User Messages<br/>Conversation Data]
        P4[RAG Documents<br/>Knowledge Base]
        P5[Vector Store<br/>Embeddings]
    end
    
    T1 --> S1
    T2 --> S2
    T3 --> S3
    T4 -.->|Not Implemented| S4
    
    S1 --> P1
    S2 --> P2
    S3 --> P3
    S4 --> P3
    S5 --> P3
    S6 --> P4
    S7 --> P5
    
    S5 --> P4
    S6 --> P5
```

### Security Layers

| Layer | Control | Implementation | Status |
|-------|---------|----------------|--------|
| **Network** | Docker network isolation | Internal communication only | ✅ Implemented |
| **Authentication** | API keys in headers | `apikey` header for EvolutionAPI | ✅ Implemented |
| **Authorization** | Instance name matching | `EVOLUTION_INSTANCE_NAME` validation | ✅ Implemented |
| **Input Validation** | Event filtering | Only `MESSAGES_UPSERT` processed | ✅ Implemented |
| **Data Protection** | `.gitignore` rules | Secrets excluded from git | ✅ Implemented |
| **Error Handling** | Safe fallbacks | Default response on errors | ✅ Implemented |
| **Rate Limiting** | Request throttling | Not implemented | ❌ Missing |
| **Encryption** | TLS/HTTPS | Not implemented (internal only) | ❌ Missing |
| **Audit Logging** | Request logging | Basic print/logging | ⚠️ Partial |

---

### Data Flow Security

```mermaid
sequenceDiagram
    participant User as WhatsApp User
    participant WhatsApp as WhatsApp
    participant EvoAPI as EvolutionAPI
    participant Bot as Bot (FastAPI)
    participant Redis as Redis
    participant LLM as OpenAI/Groq

    User->>WhatsApp: Send message
    Note over WhatsApp: Encrypted in transit
    WhatsApp->>EvoAPI: Webhook event
    Note over EvoAPI: Validate instance
    
    EvoAPI->>Bot: POST /webhook
    Note over Bot: No auth check (internal network)
    
    Bot->>Bot: Extract message
    Bot->>Bot: Filter event type
    Bot->>Bot: Filter group chats
    
    Bot->>Redis: Buffer message
    Note over Redis: Internal Docker network
    
    Bot->>Redis: Get buffered messages
    Bot->>Redis: Get chat history
    
    Bot->>LLM: Send prompt + context
    Note over LLM: HTTPS to external API
    Note over LLM: API key in header
    
    LLM-->>Bot: AI response
    Note over LLM: Encrypted in transit
    
    Bot->>EvoAPI: Send reply
    Note over EvoAPI: API key authentication
    
    EvoAPI->>WhatsApp: Deliver message
    WhatsApp->>User: Receive response
```

**Security Checkpoints:**

| Step | Data | Protection | Risk |
|------|------|------------|------|
| User → WhatsApp | Message content | WhatsApp E2E encryption | Low |
| WhatsApp → EvolutionAPI | Webhook payload | HTTPS | Low |
| EvolutionAPI → Bot | Webhook payload | Internal network only | Medium |
| Bot → Redis | Message buffer | Internal network only | Low |
| Bot → LLM | Prompt + context | HTTPS + API key | Low |
| LLM → Bot | AI response | HTTPS | Low |
| Bot → EvolutionAPI | Reply message | Internal network + API key | Low |

---

## State Diagrams

### Message Buffer State Machine

```mermaid
stateDiagram-v2
    [*] --> Empty: No messages
    Empty --> Buffered: Message received
    Buffered --> Buffered: More messages added
    Buffered --> Processing: Debounce timeout
    Processing --> Sending: Generate AI response
    Sending --> Deleting: Send to WhatsApp
    Deleting --> Empty: Buffer cleared
    Buffered --> Cancelled: New message resets debounce
    Cancelled --> Buffered: Restart debounce timer
    Processing --> Cancelled: Task cancelled
```

### RAG Document Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Added: File in rag_files/
    Added --> Loading: Container startup
    Loading --> Embedded: Chunks + embeddings created
    Embedded --> Stored: Saved in ChromaDB
    Stored --> Archived: Moved to processed/
    Archived --> [*]: Document indexed
    Stored --> Rebuilding: New documents added
    Rebuilding --> Stored: Re-index complete
```

### Chat Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> New: First message
    New --> Active: Conversation starts
    Active --> Active: Messages exchanged
    Active --> Idle: No messages (TTL)
    Idle --> Active: New message
    Idle --> Expired: Buffer expires
    Expired --> [*]: Session ends
    Active --> [*]: Manual cleanup
```

---

## Deployment Architecture

### Docker Compose Network Topology

```mermaid
graph TB
    subgraph Docker Network: default
        subgraph Service: bot
            BotApp[FastAPI App<br/>Port 8000]
        end
        
        subgraph Service: evolution-api
            EvoManager[EvolutionAPI Manager<br/>Port 8080]
        end
        
        subgraph Service: postgres
            Postgres[(PostgreSQL<br/>Port 5432)]
        end
        
        subgraph Service: redis
            Redis[(Redis<br/>Port 6379)]
        end
    end
    
    subgraph External
        User[WhatsApp User]
        OpenAI[OpenAI API]
        Groq[Groq API]
    end
    
    User -->|WhatsApp| EvoManager
    EvoManager -->|Internal| BotApp
    BotApp -->|HTTPS| OpenAI
    BotApp -->|HTTPS| Groq
    
    EvoManager --> Postgres
    EvoManager --> Redis
    BotApp --> Redis
```

### Volume Mounts

```mermaid
graph LR
    subgraph Host Machine
        H1[./vectorstore_data]
        H2[./rag_files]
        H3[evolution_instances]
        H4[postgres_data]
        H5[redis]
    end
    
    subgraph Docker Volumes
        V1[vectorstore_data]
        V2[rag_files]
        V3[evolution_instances]
        V4[postgres_data]
        V5[redis]
    end
    
    H1 <--> V1
    H2 <--> V2
    H3 <--> V3
    H4 <--> V4
    H5 <--> V5
    
    V1 -->|/app/vectorstore| Bot
    V2 -->|/app/rag_files| Bot
    V3 -->|/evolution/instances| EvolutionAPI
    V4 -->|/var/lib/postgresql/data| PostgreSQL
    V5 -->|/data| Redis
```

---

## Next Steps

→ [Authentication & Security](authentication-security.md) - Detailed security guide
→ [Development Guide](development.md) - Extending the system
→ [Deployment Guide](deployment.md) - Production deployment
