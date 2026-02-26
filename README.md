# WhatsApp AI Bot (EvolutionAPI + FastAPI + LangChain)

Production-ready starter for an **AI-powered WhatsApp chatbot** using **EvolutionAPI** (WhatsApp integration), **FastAPI** (webhook/API), and **LangChain** (LLM + conversation orchestration).  
Supports **RAG (Retrieval-Augmented Generation)** by indexing local documents from `rag_files/`.

> LLM provider: **OpenAI** or **Groq** (choose one via environment variables).

---

## Table of Contents

- [WhatsApp AI Bot (EvolutionAPI + FastAPI + LangChain)](#whatsapp-ai-bot-evolutionapi--fastapi--langchain)
  - [Table of Contents](#table-of-contents)
  - [Features](#features)
  - [Architecture](#architecture)
  - [Tech Stack](#tech-stack)
  - [Project Structure](#project-structure)
  - [Prerequisites](#prerequisites)
  - [Quickstart (Docker)](#quickstart-docker)
    - [1) Clone](#1-clone)
    - [2) Create your `.env`](#2-create-your-env)
    - [3) (Optional) Add RAG documents](#3-optional-add-rag-documents)
    - [4) Build \& run](#4-build--run)
    - [5) Open EvolutionAPI Manager](#5-open-evolutionapi-manager)
  - [Configuration](#configuration)
    - [Environment Variables](#environment-variables)
      - [LLM Provider (choose one)](#llm-provider-choose-one)
      - [EvolutionAPI](#evolutionapi)
      - [Prompts / Behavior](#prompts--behavior)
    - [Prompts](#prompts)
    - [RAG Documents](#rag-documents)
  - [EvolutionAPI Setup](#evolutionapi-setup)
    - [1) Create/connect an instance](#1-createconnect-an-instance)
    - [2) Configure webhook + event](#2-configure-webhook--event)
  - [Usage](#usage)
  - [Troubleshooting](#troubleshooting)
    - [Bot does not receive messages](#bot-does-not-receive-messages)
    - [AI does not respond / errors during generation](#ai-does-not-respond--errors-during-generation)
    - [RAG does not seem to work](#rag-does-not-seem-to-work)
  - [Security Notes](#security-notes)
  - [Roadmap](#roadmap)
  - [License](#license)
- [Project Images](#project-images)

---

## Features

- WhatsApp integration through **EvolutionAPI**
- Webhook receiver built with **FastAPI**
- AI responses with **LangChain**
- Supports **OpenAI** or **Groq** models
- **RAG**: use your own documents as a knowledge base (`rag_files/`)
- Containerized deployment with **Docker Compose**
- Configurable system prompts via `.env`

---

## Architecture

**High-level flow:**

1. A message arrives on WhatsApp
2. **EvolutionAPI** emits an event (e.g., `MESSAGES_UPSERT`) to the bot webhook
3. The bot (FastAPI) processes the payload, builds context/memory, optionally retrieves relevant docs (RAG)
4. The bot generates a response using an LLM (OpenAI/Groq)
5. The bot sends the reply back to WhatsApp via **EvolutionAPI**

---

## Tech Stack

- **Python** (FastAPI)
- **EvolutionAPI** (WhatsApp provider + Manager UI)
- **LangChain** (chains, memory, retrieval)
- **OpenAI** or **Groq** (LLM provider)
- **Docker / Docker Compose**

---

## Project Structure

- `app.py` — FastAPI app (webhook endpoint)
- `evolution_api.py` — EvolutionAPI client/helpers (auth, send messages, instance usage)
- `chains.py` — LangChain chains (LLM + RAG orchestration)
- `prompts.py` — prompt templates / prompt helpers
- `memory.py` — conversation memory management
- `message_buffer.py` — message buffering/aggregation utilities
- `vectorstore.py` — vector store/index logic for RAG
- `rag_files/` — place documents here to be indexed for RAG
- `media/` — screenshots
- `Dockerfile` / `docker-compose.yml` — container setup
- `requirements.txt` — Python dependencies
- `.env.example` — environment variable template

---

## Prerequisites

- **Docker** and **Docker Compose**
- A WhatsApp account to connect in EvolutionAPI
- An API key for **OpenAI** or **Groq**
- (Recommended) Basic understanding of webhooks and environment variables

---

## Quickstart (Docker)

### 1) Clone

```bash
git clone https://github.com/GabrielDLobo/05-WhatsappAIBot.git
cd 05-WhatsappAIBot
```

### 2) Create your `.env`

```bash
cp .env.example .env
```

Edit `.env` and set the required values (see [Environment Variables](#environment-variables)).

### 3) (Optional) Add RAG documents

Put documents inside:

```text
rag_files/
```

### 4) Build & run

```bash
docker-compose up --build
```

### 5) Open EvolutionAPI Manager

- http://localhost:8080/manager

Create/connect a WhatsApp instance and configure the webhook (see [EvolutionAPI Setup](#evolutionapi-setup)).

---

## Configuration

### Environment Variables

Create `.env` from `.env.example` and configure at least:

#### LLM Provider (choose one)

- `OPENAI_API_KEY` **OR**
- `GROQ_API_KEY`

> Keep only one provider configured to avoid ambiguity.

#### EvolutionAPI

- `AUTHENTICATION_API_KEY` — EvolutionAPI authentication key/token
- `EVOLUTION_INSTANCE_NAME` — must match **exactly** the instance name created in EvolutionAPI Manager

#### Prompts / Behavior

- `AI_SYSTEM_PROMPT` — defines the assistant role, rules, tone
- `AI_CONTEXTUALIZE_PROMPT` — used to contextualize user input (e.g., rewriting, summarizing, adding context)

> Important: configure prompts **before** running containers so the app starts with the correct behavior.

### Prompts

You can tailor the bot to your product/domain by editing:

- `AI_SYSTEM_PROMPT`: “What the assistant is” and “what it must/must not do”
- `AI_CONTEXTUALIZE_PROMPT`: how to derive context from recent messages, user metadata, etc.

Good prompt practices:
- Make constraints explicit (what the bot cannot do)
- Define the target audience and language
- Add escalation guidance (“if unsure, ask a clarifying question”)

### RAG Documents

Place documents you want the bot to use as a knowledge base in:

```text
rag_files/
```

Typical uses:
- FAQs
- Product docs
- Policies and procedures
- Internal knowledge base exports

If answers feel outdated, re-check the contents of `rag_files/` and rebuild containers so indexing runs again.

---

## EvolutionAPI Setup

### 1) Create/connect an instance

Open:

- http://localhost:8080/manager

Create a new instance and connect it to WhatsApp.

**Important:** the instance name must match `EVOLUTION_INSTANCE_NAME`.

### 2) Configure webhook + event

In the instance settings:

- Webhook URL:
  ```text
  http://bot:8000/webhook
  ```
- Enable event:
  - `MESSAGES_UPSERT`

This instructs EvolutionAPI to forward new messages to the bot.

---

## Usage

After everything is configured:

1. Send a WhatsApp message to the connected number
2. The bot should respond automatically

To inspect runtime behavior:

```bash
docker-compose logs -f
```

---

## Troubleshooting

### Bot does not receive messages
- Check EvolutionAPI instance webhook is exactly:
  - `http://bot:8000/webhook`
- Ensure `MESSAGES_UPSERT` event is enabled
- Ensure `EVOLUTION_INSTANCE_NAME` matches the instance name in EvolutionAPI Manager
- Confirm `AUTHENTICATION_API_KEY` is valid

### AI does not respond / errors during generation
- Ensure you set **one** provider:
  - `OPENAI_API_KEY` or `GROQ_API_KEY`
- Check container logs:
  - `docker-compose logs -f`
- Confirm prompts are not empty/invalid (`AI_SYSTEM_PROMPT`, `AI_CONTEXTUALIZE_PROMPT`)

### RAG does not seem to work
- Ensure documents exist in `rag_files/`
- Rebuild containers to re-index:
  ```bash
  docker-compose up --build
  ```

---

## Security Notes

- **Never commit `.env`** (use `.env.example` instead).
- Treat `OPENAI_API_KEY`, `GROQ_API_KEY`, and `AUTHENTICATION_API_KEY` as secrets.
- Consider validating webhook payload signatures (if available in your EvolutionAPI setup).
- Apply rate limiting and spam protection if exposing this publicly.

---

## Roadmap

Ideas for improvements:
- Add request validation/signature verification for webhook payloads
- Add persistent storage for memory (Redis/Postgres)
- Add better observability (structured logs, tracing)
- Add tests for webhook parsing and chain execution
- Add multi-tenant support (multiple WhatsApp instances)

---

## License

No license file is included by default. Add a license if you plan to distribute or use this project commercially.

# Project Images

![alt text](</media/1.png>)
![alt text](</media/2.png>)
![alt text](</media/3.png>)
