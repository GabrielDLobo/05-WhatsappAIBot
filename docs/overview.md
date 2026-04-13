# Project Overview

## Introduction

WhatsApp AI Bot is a production-ready intelligent chatbot designed for WhatsApp that provides informative consultations about Brazilian Labor Law (CLT - Consolidação das Leis do Trabalho). The system combines AI language models with a RAG (Retrieval-Augmented Generation) knowledge base to deliver accurate, context-aware responses to labor law inquiries.

## Features

### Core Features

- **WhatsApp Integration**: Full integration with WhatsApp via EvolutionAPI for real-time messaging
- **AI-Powered Responses**: Intelligent responses using OpenAI (GPT-4o-mini) or Groq LLMs
- **RAG Knowledge Base**: Document retrieval system for accurate CLT consultation
- **Conversation Memory**: Persistent chat history using Redis for contextual conversations
- **Message Buffering**: Smart debounce mechanism to group rapid messages and provide comprehensive responses
- **Docker Deployment**: Fully containerized setup with Docker Compose

### Technical Features

- **FastAPI Webhook**: High-performance async webhook receiver
- **Dual LLM Support**: Switch between OpenAI and Groq providers
- **Dual Embedding Support**: HuggingFace or OpenAI embeddings for vector store
- **Legal Citation**: Automatically cites relevant CLT articles and sections
- **Safe Fallbacks**: Provides safe responses when knowledge base is insufficient
- **Metadata Extraction**: Intelligent document categorization by legal theme

## Architecture

### High-Level Flow

```mermaid
sequenceDiagram
    participant User as WhatsApp User
    participant WA as WhatsApp
    participant Evo as EvolutionAPI
    participant Bot as FastAPI Bot
    participant Redis as Redis
    participant VS as Vector Store
    participant LLM as LLM (OpenAI/Groq)

    User->>WA: Send message
    WA->>Evo: Message received
    Evo->>Bot: Webhook (MESSAGES_UPSERT)
    Bot->>Redis: Buffer message
    Note over Bot,Redis: Debounce delay
    Bot->>Redis: Retrieve buffered messages
    Bot->>VS: Retrieve relevant documents
    VS-->>Bot: Return context (top 5)
    Bot->>LLM: Generate response with context
    LLM-->>Bot: AI response
    Bot->>Evo: Send reply via API
    Evo->>WA: Deliver message
    WA->>User: Receive response
```

### Component Architecture

```mermaid
graph TB
    subgraph External Services
        WA[WhatsApp]
        OpenAI[OpenAI API]
        Groq[Groq API]
    end

    subgraph EvolutionAPI Stack
        EvoAPI[EvolutionAPI v2.1.1]
        Postgres[(PostgreSQL)]
        EvoRedis[(Redis)]
    end

    subgraph Bot Stack
        FastAPI[FastAPI App]
        BotRedis[(Redis)]
        VectorStore[(Chroma DB)]
    end

    WA <-->|Webhook| EvoAPI
    EvoAPI <-->|Store Data| Postgres
    EvoAPI <-->|Cache| EvoRedis
    EvoAPI -->|Webhook Event| FastAPI
    FastAPI <-->|Message Buffer| BotRedis
    FastAPI <-->|Conversation History| BotRedis
    FastAPI <-->|Document Retrieval| VectorStore
    FastAPI -->|LLM Request| OpenAI
    FastAPI -->|LLM Request| Groq
```

## Tech Stack

### Backend

- **Python 3.13**: Primary programming language
- **FastAPI 0.117.1**: Async web framework for webhook handling
- **Uvicorn 0.37.0**: ASGI server for FastAPI

### AI & Machine Learning

- **LangChain 0.3.27**: LLM orchestration framework
  - langchain-core: Core abstractions
  - langchain-community: Community integrations
  - langchain-openai: OpenAI provider
  - langchain-groq: Groq provider
- **OpenAI 2.1.0**: GPT-4o-mini model for text generation
- **Groq 0.31.1**: Alternative LLM provider
- **Sentence Transformers 5.1.1**: Embedding models for RAG
- **HuggingFace Hub 0.35.1**: Model hosting for embeddings

### Vector Store & Search

- **ChromaDB 1.1.0**: Vector database for document retrieval
- **PyPDF 2.1.0**: PDF document parsing
- **Scikit-learn 1.7.2**: ML utilities for text processing

### Data Storage

- **Redis 6.4.0**: In-memory data store for message buffering and chat history
- **PostgreSQL 15**: Relational database for EvolutionAPI data

### Infrastructure

- **Docker**: Containerization platform
- **Docker Compose**: Multi-container orchestration
- **EvolutionAPI v2.1.1**: WhatsApp integration

### Utilities

- **python-dotenv 1.1.1**: Environment variable management
- **requests 2.32.5**: HTTP client for API calls
- **asyncio 4.0.0**: Async I/O handling

## System Capabilities

### CLT Consultation Scope

The bot is designed to provide informative responses on labor law topics including:

- **Vacation Rights** (Férias): Duration, payment, accrual periods
- **Termination** (Rescisão): Severance, notice periods, FGTS
- **Working Hours** (Jornada): Overtime, breaks, maximum hours
- **FGTS**: Severance fund rules and withdrawals
- **Salary**: Payment rules, bonuses, deductions
- **Benefits**: Health insurance, transportation, meal vouchers

### Response Format

The bot follows a structured response format:

1. **Triage**: Confirms the topic and asks clarifying questions if needed
2. **Summary**: Objective explanation in up to 4 sentences
3. **Legal Basis**: Cites relevant CLT articles and sections
4. **Next Steps**: Practical guidance (2-4 items)
5. **Disclaimer**: Notes that responses are informative, not legal advice

## Limitations

- **Informative Only**: Does not replace professional legal advice
- **Document-Dependent**: Response quality depends on RAG knowledge base
- **Portuguese Language**: Optimized for Brazilian Portuguese
- **No Legal Drafting**: Cannot write petitions, defenses, or legal strategies
- **Single Instance**: Currently supports one WhatsApp instance

## Use Cases

### Primary Use Cases

1. **Employee Self-Service**: Workers can quickly check their rights
2. **HR Support**: Company HR teams can reference labor law provisions
3. **Legal Triage**: Initial screening before consulting a lawyer
4. **Training**: Educational tool for labor law awareness

### Example Interactions

```
User: "Quantos dias de férias eu tenho direito?"
Bot: [Responds with CLT Article 129, citing 30-day minimum]

User: "Como funciona a rescisão sem justa causa?"
Bot: [Explains termination rights, citing Articles 487-492]

User: "Posso ser demitido durante licença médica?"
Bot: [Provides guidance on job protection during medical leave]
```

## Performance Characteristics

- **Message Processing**: ~2-5 seconds (depends on LLM response time)
- **Document Retrieval**: Top 5 most relevant chunks from knowledge base
- **Debounce Delay**: 10 seconds (configurable) to group rapid messages
- **Memory TTL**: 300 seconds buffer expiration
- **Concurrent Users**: Supports multiple simultaneous chat sessions

## Next Steps

- Read the [Prerequisites](prerequisites.md) to understand system requirements
- Follow the [Installation Guide](installation.md) to set up the project
- Configure the system using the [Configuration Guide](configuration.md)
