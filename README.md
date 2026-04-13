# WhatsApp AI Bot - Documentation

<div align="center">

![WhatsApp AI Bot](https://img.icons8.com/color/96/000000/whatsapp--v1.png)

**A production-ready WhatsApp AI chatbot with EvolutionAPI, FastAPI, and LangChain**

[View Full Documentation](https://gabrieldlobo.github.io/05-WhatsappAIBot/) • [GitHub Repository](https://github.com/GabrielDLobo/05-WhatsappAIBot)

</div>

---

## 📚 Documentation Index

### Getting Started

• [Overview](https://gabrieldlobo.github.io/05-WhatsappAIBot/overview/) - Project overview and key features  
• [Prerequisites](https://gabrieldlobo.github.io/05-WhatsappAIBot/prerequisites/) - Requirements before installation  
• [Installation](https://gabrieldlobo.github.io/05-WhatsappAIBot/installation/) - Step-by-step installation guide  
• [Configuration](https://gabrieldlobo.github.io/05-WhatsappAIBot/configuration/) - Project configuration and settings

### Development

• [Project Structure](https://gabrieldlobo.github.io/05-WhatsappAIBot/project-structure/) - Directory and file organization  
• [Guidelines](https://gabrieldlobo.github.io/05-WhatsappAIBot/guidelines/) - Coding standards and best practices  
• [Development](https://gabrieldlobo.github.io/05-WhatsappAIBot/development/) - Development workflow and tools  
• [Testing](https://gabrieldlobo.github.io/05-WhatsappAIBot/testing/) - Testing strategies and commands

### Technical Documentation

• [API Endpoints](https://gabrieldlobo.github.io/05-WhatsappAIBot/api-endpoints/) - Complete API reference  
• [System Modeling](https://gabrieldlobo.github.io/05-WhatsappAIBot/system-modeling/) - Data models and architecture diagrams  
• [Authentication & Security](https://gabrieldlobo.github.io/05-WhatsappAIBot/authentication-security/) - Security implementation

### Deployment & Contribution

• [Deployment](https://gabrieldlobo.github.io/05-WhatsappAIBot/deployment/) - Deployment guide  
• [Contributing](https://gabrieldlobo.github.io/05-WhatsappAIBot/contributing/) - How to contribute  
• [Release Notes](https://gabrieldlobo.github.io/05-WhatsappAIBot/release-notes/) - Version history and changelog

---

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/GabrielDLobo/05-WhatsappAIBot.git
cd 05-WhatsappAIBot

# Create your .env file
cp .env.example .env

# Edit .env with your API keys
# See Configuration section in the documentation for details

# Start with Docker Compose
docker-compose up --build
```

## 📦 Docker Quick Start

```bash
# Start all services
docker-compose up -d

# Access the bot
# EvolutionAPI Manager: http://localhost:8080/manager
# Bot Webhook: http://localhost:8000/webhook
```

## 🔑 Default Access

• EvolutionAPI Manager: `http://localhost:8080/manager`  
• Bot Webhook: `http://localhost:8000/webhook`  
• API Documentation: `http://localhost:8000/docs`

---

## 📖 What is WhatsApp AI Bot?

The WhatsApp AI Bot is a complete production-ready solution for creating intelligent WhatsApp chatbots that can:

• ✅ Receive and respond to WhatsApp messages in real-time  
• ✅ Use AI (OpenAI/Groq) for intelligent responses  
• ✅ Implement RAG (Retrieval-Augmented Generation) for context-aware answers  
• ✅ Manage conversation memory and history  
• ✅ Handle multiple instances with EvolutionAPI  
• ✅ Deploy easily with Docker Compose  
• ✅ Configure behavior through environment variables

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         WhatsApp User                       │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      EvolutionAPI                           │
│           (WhatsApp Integration & Message Router)           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Webhook Handler                   │
│               (Message Reception & Routing)                 │
└─────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │   Memory     │  │   RAG Index  │  │   LangChain  │
    │  Management  │  │  (Chroma DB) │  │    Chain     │
    └──────────────┘  └──────────────┘  └──────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    LLM Provider                             │
│              (OpenAI or Groq API)                           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Response Generation                       │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Send to WhatsApp                          │
│                 (via EvolutionAPI)                          │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 Key Features

| Feature | Description |
|---------|-------------|
| **Real-time Messaging** | Send and receive WhatsApp messages instantly |
| **AI-Powered Responses** | Generate intelligent responses using OpenAI or Groq |
| **RAG Integration** | Retrieve context from custom documents for accurate answers |
| **Conversation Memory** | Maintain chat history and context across messages |
| **Multiple Providers** | Support for OpenAI, Groq, and HuggingFace embeddings |
| **EvolutionAPI Integration** | Seamless WhatsApp integration |
| **Docker Ready** | Easy deployment with docker-compose |
| **Webhook Support** | Receive events from EvolutionAPI |
| **Environment Configuration** | All settings via `.env` file |

---

## 🛠️ Tech Stack

| Category | Technology |
|----------|-----------|
| Backend | FastAPI, Python 3.11+ |
| WhatsApp Integration | EvolutionAPI |
| AI/ML | LangChain, OpenAI/Groq API |
| Database | Chroma (Vector Store) |
| Deployment | Docker, docker-compose |
| API Documentation | Swagger/OpenAPI |

---

## � Project Screenshots

### EvolutionAPI Manager

![WhatsApp AI Bot - EvolutionAPI Manager](media/1.png)

### Bot Interface

![WhatsApp AI Bot - Interface 1](media/2.png)

### Dashboard

![WhatsApp AI Bot - Dashboard](media/3.png)

---

## �📞 Support

For issues, questions, or contributions, please refer to the [Contributing Guide](https://gabrieldlobo.github.io/05-WhatsappAIBot/contributing/).

For detailed documentation, visit the [full documentation site](https://gabrieldlobo.github.io/05-WhatsappAIBot/).

---

**Version:** 1.0.0  
**Last Updated:** April 2026  
**License:** MIT

Made with [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/)
