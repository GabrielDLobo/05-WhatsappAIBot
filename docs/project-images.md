# Project Images

This document contains screenshots and visual documentation of the WhatsApp AI Bot project.

## Application Screenshots

### Screenshot 1

![WhatsApp AI Bot Interface](../media/1.png)

**Description**: Main application interface showing bot interaction.

---

### Screenshot 2

![EvolutionAPI Manager](../media/2.png)

**Description**: EvolutionAPI Manager dashboard for instance configuration.

---

### Screenshot 3

![Bot Response Example](../media/3.png)

**Description**: Example of bot response with CLT consultation.

---

## Architecture Diagrams

### System Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   WhatsApp  │─────▶│ EvolutionAPI │─────▶│  FastAPI    │
│   User      │      │  (v2.1.1)    │      │  Bot        │
└─────────────┘      └──────────────┘      └─────────────┘
                            │                      │
                            ▼                      ▼
                      ┌──────────┐          ┌──────────────┐
                      │PostgreSQL│          │  OpenAI/Groq │
                      └──────────┘          └──────────────┘
                            │                      ▲
                            ▼                      │
                      ┌──────────┐          ┌──────────────┐
                      │  Redis   │◀─────────│  ChromaDB    │
                      └──────────┘          └──────────────┘
                                                   │
                                                   ▼
                                             ┌──────────────┐
                                             │  RAG Files   │
                                             │  (PDF/TXT)   │
                                             └──────────────┘
```

---

## Component Diagrams

### Message Flow

```
User Message
    │
    ▼
┌─────────────────────────────────┐
│  EvolutionAPI Webhook Event     │
│  (MESSAGES_UPSERT)              │
└─────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────┐
│  FastAPI /webhook Endpoint      │
│  - Extract message              │
│  - Filter events                │
│  - Filter groups                │
└─────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────┐
│  Message Buffer (Redis)         │
│  - Debounce: 10 seconds         │
│  - TTL: 300 seconds             │
│  - Aggregate messages           │
└─────────────────────────────────┘
    │
    ▼ (after debounce)
┌─────────────────────────────────┐
│  RAG Chain                      │
│  - Get chat history             │
│  - Retrieve documents (k=5)     │
│  - Generate response            │
└─────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────┐
│  Send Reply via EvolutionAPI    │
│  - POST /message/sendText       │
│  - Authentication: API key      │
└─────────────────────────────────┘
    │
    ▼
User Receives Response
```

---

## Technology Stack Visualization

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend Layer                        │
│                                                         │
│  WhatsApp Mobile App  ◄──►  WhatsApp Web               │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                 Integration Layer                        │
│                                                         │
│  EvolutionAPI v2.1.1                                     │
│  - Instance Management                                   │
│  - Webhook Configuration                                 │
│  - Message Routing                                       │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                  Application Layer                       │
│                                                         │
│  FastAPI (Python 3.13)                                   │
│  ┌──────────────────────────────────────────────────┐  │
│  │  app.py           │  Webhook endpoint            │  │
│  │  chains.py        │  RAG orchestration           │  │
│  │  message_buffer.py│  Debounce logic              │  │
│  │  memory.py        │  Session management          │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                          │
                ┌─────────┴─────────┐
                ▼                   ▼
┌──────────────────────┐  ┌─────────────────────────────┐
│    Data Layer        │  │    External Services         │
│                      │  │                              │
│  PostgreSQL          │  │  OpenAI API                  │
│  Redis               │  │  Groq API                    │
│  ChromaDB            │  │  HuggingFace                 │
│  Vector Store        │  │                              │
└──────────────────────┘  └─────────────────────────────┘
```

---

## File Structure Diagram

```
05-WhatsappAIBot/
│
├── 📄 app.py                      FastAPI webhook app
├── 📄 chains.py                   LangChain RAG chains
├── 📄 config.py                   Environment config
├── 📄 evolution_api.py            EvolutionAPI client
├── 📄 memory.py                   Conversation memory
├── 📄 message_buffer.py           Message debouncing
├── 📄 prompts.py                  Prompt templates
├── 📄 vectorstore.py              ChromaDB management
│
├── 📦 requirements.txt            Python dependencies
├── 🐳 Dockerfile                  Bot container
├── 🐳 docker-compose.yml          Service orchestration
├── 🔧 .env.example                Config template
├── 🚫 .gitignore                  Git ignore rules
│
├── 📁 docs/                       Documentation
│   ├── index.md
│   ├── overview.md
│   ├── prerequisites.md
│   └── ... (16 total files)
│
├── 📁 rag_files/                  Knowledge base
│   └── processed/                 Archive
│
├── 📁 vectorstore/                ChromaDB data
├── 📁 vectorstore_data/           Docker volume
├── 📁 media/                      Screenshots
│   ├── 1.png
│   ├── 2.png
│   └── 3.png
│
└── 📁 __pycache__/                Python cache
```

---

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Production Server                     │
│                                                         │
│  ┌───────────────────────────────────────────────────┐ │
│  │              Docker Network                        │ │
│  │                                                    │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐       │ │
│  │  │   Bot    │  │   Evo    │  │ Postgres │       │ │
│  │  │  :8000   │  │   API    │  │  :5432   │       │ │
│  │  │          │  │  :8080   │  │          │       │ │
│  │  └──────────┘  └──────────┘  └──────────┘       │ │
│  │       │              │              │             │ │
│  │       └──────────────┴──────────────┘             │ │
│  │                      │                            │ │
│  │               ┌──────────┐                         │ │
│  │               │  Redis   │                         │ │
│  │               │  :6379   │                         │ │
│  │               └──────────┘                         │ │
│  └───────────────────────────────────────────────────┘ │
│                      │                                  │
│                      ▼                                  │
│              ┌──────────────┐                          │
│              │    Nginx     │                          │
│              │  Reverse     │                          │
│              │   Proxy      │                          │
│              │  :80/:443    │                          │
│              └──────────────┘                          │
└─────────────────────────────────────────────────────────┘
           │                              │
           ▼                              ▼
    ┌──────────────┐              ┌──────────────┐
    │  OpenAI API  │              │  Groq API    │
    │  (HTTPS)     │              │  (HTTPS)     │
    └──────────────┘              └──────────────┘
```

---

## User Interface Flow

```
┌─────────────────────────────────────────────────────┐
│                 User Experience                      │
│                                                      │
│  1. User opens WhatsApp                             │
│     ┌──────────────────────────────────────┐       │
│     │  📱 WhatsApp Chat                    │       │
│     │  ┌──────────────────────────────┐   │       │
│     │  │ You: Quantos dias de férias? │   │       │
│     │  └──────────────────────────────┘   │       │
│     └──────────────────────────────────────┘       │
│                     │                               │
│                     ▼ (wait 10-15 seconds)         │
│     ┌──────────────────────────────────────┐       │
│     │  🤖 Bot Response                     │       │
│     │  ┌──────────────────────────────┐   │       │
│     │  │ De acordo com o Art. 129...  │   │       │
│     │  │                              │   │       │
│     │  │ 1. Triagem: Férias           │   │       │
│     │  │ 2. Resumo: ...               │   │       │
│     │  │ 3. Fundamentação: Art. 129   │   │       │
│     │  │ 4. Próximos passos: ...      │   │       │
│     │  └──────────────────────────────┘   │       │
│     └──────────────────────────────────────┘       │
│                                                      │
└─────────────────────────────────────────────────────┘
```

---

## RAG Document Processing

```
┌─────────────────────────────────────────────────────────┐
│              RAG Document Pipeline                       │
│                                                          │
│  ┌────────────┐                                         │
│  │  PDF/TXT   │  Input documents                        │
│  │  Files     │  rag_files/*.pdf, *.txt                 │
│  └────────────┘                                         │
│       │                                                  │
│       ▼                                                  │
│  ┌────────────┐                                         │
│  │  Document  │  PyPDFLoader / TextLoader               │
│  │  Loading   │  Extract text content                   │
│  └────────────┘                                         │
│       │                                                  │
│       ▼                                                  │
│  ┌────────────┐                                         │
│  │  Metadata  │  Extract theme from filename            │
│  │  Extraction│  ferias, rescisao, jornada, geral       │
│  └────────────┘                                         │
│       │                                                  │
│       ▼                                                  │
│  ┌────────────┐                                         │
│  │  Text      │  RecursiveCharacterTextSplitter         │
│  │  Splitting │  chunk_size=1000, overlap=200           │
│  └────────────┘                                         │
│       │                                                  │
│       ▼                                                  │
│  ┌────────────┐                                         │
│  │ Embedding  │  HuggingFace / OpenAI                   │
│  │ Generation│  Convert text to vectors                │
│  └────────────┘                                         │
│       │                                                  │
│       ▼                                                  │
│  ┌────────────┐                                         │
│  │  ChromaDB  │  Persistent vector store                │
│  │  Storage   │  vectorstore/                           │
│  └────────────┘                                         │
│       │                                                  │
│       ▼                                                  │
│  ┌────────────┐                                         │
│  │  Archive   │  Move to processed/                     │
│  │  Processed │  Prevent reprocessing                   │
│  └────────────┘                                         │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

## Configuration Management

```
┌─────────────────────────────────────────────────────┐
│              Environment Configuration               │
│                                                      │
│  .env.example (Template)                            │
│       │                                              │
│       ▼ copy & edit                                  │
│  .env (Your Configuration)                          │
│       │                                              │
│       ▼ loaded by                                    │
│  config.py                                          │
│       │                                              │
│       ├─▶ LLM Settings                              │
│       │    - LLM_PROVIDER                            │
│       │    - OPENAI_API_KEY                          │
│       │    - GROQ_API_KEY                            │
│       │                                              │
│       ├─▶ Prompts                                   │
│       │    - AI_SYSTEM_PROMPT                        │
│       │    - AI_CONTEXTUALIZE_PROMPT                 │
│       │                                              │
│       ├─▶ EvolutionAPI                              │
│       │    - EVOLUTION_API_URL                       │
│       │    - EVOLUTION_INSTANCE_NAME                 │
│       │    - AUTHENTICATION_API_KEY                  │
│       │                                              │
│       ├─▶ RAG                                       │
│       │    - VECTOR_STORE_PATH                       │
│       │    - RAG_FILES_DIR                           │
│       │                                              │
│       └─▶ Redis/Buffer                              │
│            - CACHE_REDIS_URI                         │
│            - DEBOUNCE_SECONDS                        │
│            - BUFFER_TTL                              │
│                                                      │
└─────────────────────────────────────────────────────┘
```

---

## Image Gallery

### Image References

For use in README.md and other documentation:

```markdown
![Bot Interface](media/1.png)
![EvolutionAPI Manager](media/2.png)
![Bot Response](media/3.png)
```

### Adding New Screenshots

1. Place image in `media/` directory
2. Use descriptive filename (e.g., `webhook-logs.png`)
3. Update this document with image reference
4. Add description and context

### Image Guidelines

- **Format**: PNG or JPG
- **Resolution**: 1920x1080 minimum
- **Content**: Remove sensitive information
- **Description**: Always include alt text
- **Context**: Explain what the image shows

---

## Diagram Legend

- `┌─┐` Box: Component or service
- `──▶` Arrow: Data flow or interaction
- `│` Vertical line: Connection or hierarchy
- `▼` Down arrow: Process flow direction

---

## Next Steps

→ [Release Notes](release-notes.md) - Version history and changelog
→ [Overview](overview.md) - Project features and architecture
