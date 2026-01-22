# 05-WhatsappAIBot

An AI-powered chatbot for WhatsApp built with EvolutionAPI, FastAPI, LangChain, and OpenAI. This bot provides intelligent conversational capabilities with context awareness, conversation memory, and Retrieval-Augmented Generation for enhanced responses based on custom knowledge bases.

## Main Features

- AI-powered conversational interface through WhatsApp
- Integration with EvolutionAPI for WhatsApp messaging
- Context-aware responses using LangChain
- Conversation memory management for multi-turn dialogues
- Retrieval-Augmented Generation using vector stores
- Support for multiple AI providers (OpenAI and Groq)
- Message buffering and debouncing for better UX
- Redis caching for improved performance
- Docker containerization for easy deployment
- PostgreSQL database integration for data persistence

---

## Table of Contents

- [Technologies](#technologies)
- [Requirements](#requirements)
- [Setup Instructions](#setup-instructions)
- [Running Locally](#running-locally)
- [Running with Docker](#running-with-docker)
- [Configuration](#configuration)
- [License](#license)

---

## Technologies

This project leverages the following key technologies:

- **Backend**:
  - FastAPI 0.117.1
  - Python 3.8+
  - Uvicorn 0.37.0
- **AI & Machine Learning**:
  - OpenAI 2. 1.0
  - Groq 0.31.1
  - LangChain 0.3.27
  - LangChain Community 0.3.29
  - LangChain OpenAI 0.3.34
  - LangChain Groq 0.3.8
- **Vector Store & Embeddings**:
  - ChromaDB 1.1.0
  - Sentence Transformers 5.1.1
  - FAISS (via LangChain)
- **WhatsApp Integration**:
  - EvolutionAPI
- **Database & Caching**:
  - PostgreSQL
  - Redis 6.4. 0
  - SQLAlchemy 2.0.43
- **Containerization**:
  - Docker
  - Docker Compose
- **Additional Libraries**:
  - Pillow 11.3.0
  - python-dotenv 1.1.1
  - requests 2.32.5

---

## Requirements

Make sure you have the following installed: 

- Python 3.8+
- Docker and Docker Compose (for containerized deployment)
- Redis (if running without Docker)
- PostgreSQL (if running without Docker)
- OpenAI API key or Groq API key
- EvolutionAPI instance

---

## Setup Instructions

### Clone the Repository

```bash
git clone https://github.com/GabrielDLobo/05-WhatsappAIBot.git
cd 05-WhatsappAIBot
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit the `.env` file with your credentials:

```env
# AI Provider (choose one)
OPENAI_API_KEY=your-openai-key-here
OPENAI_MODEL_NAME=gpt-4o-mini
OPENAI_MODEL_TEMPERATURE=0

# Or use Groq
GROQ_API_KEY=your-groq-key-here
GROQ_MODEL_NAME=openai/gpt-oss-120b
GROQ_MODEL_TEMPERATURE=0

# AI Prompts
AI_CONTEXTUALIZE_PROMPT=your-contextualize-prompt
AI_SYSTEM_PROMPT=your-system-prompt

# EvolutionAPI Configuration
EVOLUTION_API_URL=http://evolution-api:8080
EVOLUTION_INSTANCE_NAME=your-instance-name
AUTHENTICATION_API_KEY=your-auth-key
CONFIG_SESSION_PHONE_VERSION=2.3000.1015901307

# Database Configuration
DATABASE_ENABLED=true
DATABASE_PROVIDER=postgresql
DATABASE_CONNECTION_URI=postgresql://postgres:postgres@postgres:5432/evolution?schema=public
DATABASE_CONNECTION_CLIENT_NAME=evolution_exchange
DATABASE_SAVE_DATA_INSTANCE=true
DATABASE_SAVE_DATA_NEW_MESSAGE=true
DATABASE_SAVE_MESSAGE_UPDATE=true
DATABASE_SAVE_DATA_CONTACTS=true
DATABASE_SAVE_DATA_CHATS=true

# Redis Cache
CACHE_REDIS_ENABLED=true
CACHE_REDIS_URI=redis://redis:6379/6
CACHE_REDIS_PREFIX_KEY=evolution

# Vector Store Configuration
VECTOR_STORE_PATH=vectorstore
RAG_FILES_DIR=rag_files

# Message Buffer Settings
BUFFER_KEY_SUFIX=_msg_buffer
DEBOUNCE_SECONDS=10
BUFFER_TTL=300
```

---

## Running Locally

### Without Docker

1.  Ensure Redis and PostgreSQL are running locally. 

2. Update the `.env` file with local connection strings: 
   ```env
   EVOLUTION_API_URL=http://localhost:8080
   DATABASE_CONNECTION_URI=postgresql://user:password@localhost: 5432/evolution
   CACHE_REDIS_URI=redis://localhost:6379/6
   ```

3. Start the FastAPI application:
   ```bash
   uvicorn app: app --reload --host 0.0.0.0 --port 8000
   ```

4. Access the API at `http://localhost:8000`.

---

## Running with Docker

### Using Docker Compose

1. Ensure Docker and Docker Compose are installed. 

2. Build and start the containers:
   ```bash
   docker-compose up --build
   ```

3. The bot will be available and connected to EvolutionAPI automatically.

4. To stop the containers:
   ```bash
   docker-compose down
   ```

---

## Configuration

### AI Provider Setup

This bot supports two AI providers:

#### OpenAI
- Set `OPENAI_API_KEY` with your OpenAI API key
- Configure `OPENAI_MODEL_NAME` (default: gpt-4o-mini)
- Adjust `OPENAI_MODEL_TEMPERATURE` for response randomness

#### Groq
- Set `GROQ_API_KEY` with your Groq API key
- Configure `GROQ_MODEL_NAME`
- Adjust `GROQ_MODEL_TEMPERATURE` for response randomness

### EvolutionAPI Integration

The bot connects to EvolutionAPI for WhatsApp messaging.  Ensure your EvolutionAPI instance is properly configured and accessible.

### RAG Configuration

Place your knowledge base documents in the `rag_files/` directory. The bot will automatically create embeddings and use them for context-aware responses. 

---

## Project Structure

```
.
|-- app. py                  # Main FastAPI application
|-- chains. py               # LangChain chains configuration
|-- config.py               # Configuration management
|-- evolution_api.py        # EvolutionAPI integration
|-- memory.py               # Conversation memory management
|-- message_buffer.py       # Message buffering logic
|-- prompts.py              # AI prompt templates
|-- vectorstore.py          # Vector store implementation
|-- rag_files/              # Knowledge base documents
|-- media/                  # Media file storage
|-- Dockerfile              # Docker configuration
|-- docker-compose.yml      # Docker Compose setup
|-- requirements.txt        # Python dependencies
```

---

## How It Works

### Message Flow

1. User sends a message via WhatsApp
2. EvolutionAPI forwards the message to the bot via webhook
3. Message buffer accumulates messages for debouncing
4. Bot retrieves relevant context from vector store (RAG)
5. LangChain processes the message with conversation memory
6. AI generates a contextualized response
7. Response is sent back through EvolutionAPI to WhatsApp

### Conversation Memory

The bot maintains conversation history for each user, allowing for natural multi-turn dialogues with context awareness. 

### Vector Store & RAG

Documents placed in `rag_files/` are embedded and stored in a vector database. When users ask questions, relevant document chunks are retrieved and provided as context to the AI.

---

## API Endpoints

The FastAPI application exposes the following endpoints:

- `POST /webhook` - Receives messages from EvolutionAPI
- `GET /health` - Health check endpoint
- `GET /docs` - Interactive API documentation (Swagger)

---

## Development

### Adding Custom Knowledge

1. Place documents (PDF, TXT, MD) in the `rag_files/` directory
2. Restart the application to reindex documents
3. The bot will use this knowledge to answer questions

### Customizing AI Behavior

Edit the prompts in `prompts.py` or configure them via environment variables:

- `AI_CONTEXTUALIZE_PROMPT` - Prompt for contextualizing questions
- `AI_SYSTEM_PROMPT` - System prompt for AI behavior

---

## Deployment

Recommended platforms for deployment:

- **Docker-based**:  Any platform supporting Docker Compose
- **Cloud Providers**: AWS ECS, Google Cloud Run, DigitalOcean App Platform
- **VPS**: Deploy using Docker on any VPS provider

Ensure the following services are accessible:
- EvolutionAPI instance
- PostgreSQL database
- Redis cache
- WhatsApp Business API

---

## Security Notes

- Store API keys securely in environment variables
- Never commit the `.env` file to version control
- Use HTTPS in production
- Implement rate limiting for webhook endpoints
- Regularly update dependencies for security patches

---

## License

This project is open source, but no license was explicitly defined. 

Feel free to clone, use, and contribute back! 

---

## Contributing

Pull requests are welcome! For large changes, consider opening an issue first to discuss what you would like to change.

---

# Project Images

![alt text](</media/1.png>)
![alt text](</media/2.png>)
![alt text](</media/3.png>)