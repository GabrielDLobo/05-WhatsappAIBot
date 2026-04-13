# Prerequisites

This document outlines all requirements needed before setting up the WhatsApp AI Bot project.

## System Requirements

### Operating System

- **Windows 10/11** (WSL2 recommended)
- **Linux** (Ubuntu 20.04+, Debian 11+, or equivalent)
- **macOS** (12.0 Monterey or later)

### Hardware

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | 2 cores | 4+ cores |
| RAM | 4 GB | 8+ GB |
| Storage | 10 GB | 20+ GB |
| Network | Broadband connection | Stable broadband |

> **Note**: If running embedding models locally (HuggingFace), additional RAM (8GB+) is recommended.

## Software Requirements

### Docker & Docker Compose

**Required Version**: Docker 20.10+ with Docker Compose v2+

#### Installation

**Windows:**
- Install [Docker Desktop for Windows](https://docs.docker.com/desktop/install/windows-install/)
- Enable WSL2 backend

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install docker.io docker-compose-plugin
sudo systemctl enable --now docker
```

**macOS:**
- Install [Docker Desktop for Mac](https://docs.docker.com/desktop/install/mac-install/)

#### Verify Installation

```bash
docker --version
# Expected: Docker version 20.10+

docker compose version
# Expected: Compose version v2.x.x
```

### Git

**Required Version**: Git 2.30+

#### Installation

**Windows:**
```bash
# Using winget
winget install Git.Git

# Or download from https://git-scm.com/download/win
```

**Linux:**
```bash
sudo apt update
sudo apt install git
```

**macOS:**
```bash
# Using Homebrew
brew install git

# Or install Xcode Command Line Tools
xcode-select --install
```

#### Verify Installation

```bash
git --version
# Expected: git version 2.30+
```

## External Services

### 1. WhatsApp Account

- An active WhatsApp account to connect as the bot
- A phone number dedicated to the bot (recommended for production)
- Ability to scan QR code for authentication via EvolutionAPI Manager

### 2. LLM Provider API Key

Choose **one** of the following:

#### Option A: OpenAI API Key

- **Required**: OpenAI account with API key
- **Cost**: Pay-per-use (based on token consumption)
- **Sign Up**: https://platform.openai.com/signup
- **Get API Key**: https://platform.openai.com/api-keys
- **Default Model**: `gpt-4o-mini`
- **Pricing**: Check [OpenAI Pricing](https://openai.com/pricing)

#### Option B: Groq API Key

- **Required**: Groq account with API key
- **Cost**: Free tier available, then pay-per-use
- **Sign Up**: https://console.groq.com
- **Get API Key**: https://console.groq.com/keys
- **Default Model**: `openai/gpt-oss-120b`

### 3. EvolutionAPI Access

- EvolutionAPI is included in the Docker Compose setup (no separate installation needed)
- Version: v2.1.1
- Manager UI accessible at `http://localhost:8080/manager`

## Knowledge Base (Optional but Recommended)

### RAG Documents

For the bot to provide accurate CLT information, prepare documents in:

- **PDF format** (`.pdf`)
- **Text format** (`.txt`)

**Recommended documents:**
- Consolidated CLT text (Decree-Law No. 5,452/1943)
- Company internal HR policies
- Labor law FAQs reviewed by legal team
- Relevant collective bargaining agreements

**File naming convention** (for better metadata extraction):
- `clt_ferias.pdf`
- `clt_rescisao.pdf`
- `clt_jornada.pdf`

Place these files in the `rag_files/` directory before starting the containers.

## Technical Knowledge

### Recommended Understanding

- **Webhooks**: How webhook endpoints receive and process events
- **Environment Variables**: Managing configuration via `.env` files
- **Docker Basics**: Container concepts, docker-compose usage
- **REST APIs**: Understanding API endpoints and HTTP methods
- **Python**: Basic familiarity (for development/customization)

### Helpful but Not Required

- LangChain framework concepts
- Vector databases and embeddings
- Redis as a data store
- FastAPI framework

## Network Requirements

### Ports

The following ports must be available:

| Port | Service | Purpose |
|------|---------|---------|
| 8000 | Bot (FastAPI) | Webhook endpoint |
| 8080 | EvolutionAPI | Manager UI & API |
| 5432 | PostgreSQL | EvolutionAPI database |
| 6379 | Redis | Caching & message buffer |

### Firewall/Network

- Allow outbound HTTPS traffic (for API calls to OpenAI/Groq)
- If exposing publicly, configure firewall rules and rate limiting

## Checklist

Before proceeding to [Installation](installation.md), verify:

- [ ] Docker and Docker Compose installed and running
- [ ] Git installed and configured
- [ ] WhatsApp account available
- [ ] OpenAI or Groq API key obtained
- [ ] (Optional) RAG documents prepared in `rag_files/`
- [ ] Ports 8000, 8080, 5432, 6379 available
- [ ] Basic understanding of webhooks and environment variables

## Next Steps

Once all prerequisites are met, proceed to:

→ [Installation Guide](installation.md)
