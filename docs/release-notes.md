# Release Notes

Version history and changelog for the WhatsApp AI Bot project.

---

## Version 1.0.0 (Current)

**Release Date**: April 2026

**Status**: ✅ Stable

### Features

#### Core Functionality
- ✅ WhatsApp integration via EvolutionAPI v2.1.1
- ✅ FastAPI webhook receiver for message processing
- ✅ RAG (Retrieval-Augmented Generation) system for CLT consultation
- ✅ Support for OpenAI (GPT-4o-mini) and Groq LLM providers
- ✅ Conversation memory with Redis persistence
- ✅ Message buffering with debounce mechanism
- ✅ Document indexing from PDF and TXT files
- ✅ Automatic theme extraction from document filenames

#### AI & RAG
- ✅ History-aware retriever for contextual document search
- ✅ Conversational RAG chain with chat history
- ✅ Configurable system prompts via environment variables
- ✅ Contextualize prompt for question reformulation
- ✅ Safe fallback responses when knowledge is insufficient
- ✅ Legal citation format (articles, sections)
- ✅ Structured response format (triage, summary, legal basis, next steps)

#### Infrastructure
- ✅ Docker Compose orchestration
- ✅ PostgreSQL for EvolutionAPI data
- ✅ Redis for caching and message buffering
- ✅ ChromaDB for vector storage
- ✅ Volume mounts for persistent data
- ✅ Log rotation configuration

### Technical Details

**Dependencies:**
- Python 3.13
- FastAPI 0.117.1
- LangChain 0.3.27
- ChromaDB 1.1.0
- Redis 6.4.0
- EvolutionAPI v2.1.1

**Supported LLM Providers:**
- OpenAI (gpt-4o-mini, gpt-4o, gpt-3.5-turbo)
- Groq (openai/gpt-oss-120b, llama models)

**Embedding Models:**
- HuggingFace: sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 (default)
- OpenAI embeddings (alternative)

**Document Support:**
- PDF (via PyPDFLoader)
- TXT (via TextLoader)

### Configuration

**Required Environment Variables:**
- `LLM_PROVIDER` (openai or groq)
- `OPENAI_API_KEY` or `GROQ_API_KEY`
- `EVOLUTION_INSTANCE_NAME`
- `AUTHENTICATION_API_KEY`
- `EVOLUTION_API_URL`

**Optional Environment Variables:**
- `OPENAI_MODEL_NAME`, `OPENAI_MODEL_TEMPERATURE`
- `GROQ_MODEL_NAME`, `GROQ_MODEL_TEMPERATURE`
- `EMBEDDING_PROVIDER`, `HUGGINGFACE_EMBEDDING_MODEL`
- `AI_SYSTEM_PROMPT`, `AI_CONTEXTUALIZE_PROMPT`
- `DEBOUNCE_SECONDS`, `BUFFER_TTL`
- `VECTOR_STORE_PATH`, `RAG_FILES_DIR`

### Architecture

**Services:**
1. **bot** - FastAPI application (port 8000)
2. **evolution-api** - EvolutionAPI Manager (port 8080)
3. **postgres** - PostgreSQL database (port 5432)
4. **redis** - Redis cache (port 6379)

**Data Flow:**
```
WhatsApp → EvolutionAPI → FastAPI Webhook → Message Buffer
  → RAG Chain → LLM → EvolutionAPI → WhatsApp
```

### Security

**Implemented:**
- ✅ Environment variable-based secret management
- ✅ `.gitignore` for excluding secrets
- ✅ API key authentication for EvolutionAPI
- ✅ Event filtering (MESSAGES_UPSERT only)
- ✅ Group chat filtering (exclude @g.us)
- ✅ Internal Docker network isolation
- ✅ Error handling with safe fallbacks

**Planned:**
- 🔲 Webhook signature validation
- 🔲 Rate limiting
- 🔲 Redis authentication
- 🔲 TLS for internal services
- 🔲 Audit logging

### Known Limitations

- Single conversation memory (no explicit TTL)
- No multi-tenant support
- No webhook endpoint authentication
- No rate limiting
- No explicit usage monitoring
- Single WhatsApp instance support
- No voice message support
- No image/message media processing (text only)

### Documentation

**Available Guides:**
- ✅ Project Overview
- ✅ Prerequisites
- ✅ Installation Guide
- ✅ Configuration Reference
- ✅ Guidelines & Standards
- ✅ Project Structure
- ✅ API Endpoints
- ✅ System Modeling (ERD, Architecture, Flows)
- ✅ Authentication & Security
- ✅ Development Guide
- ✅ Testing Guide
- ✅ Deployment Guide
- ✅ Contributing Guide
- ✅ Project Images

### File Structure

```
05-WhatsappAIBot/
├── app.py                      (50 lines)
├── chains.py                   (60 lines)
├── config.py                   (70 lines)
├── evolution_api.py            (50 lines)
├── memory.py                   (20 lines)
├── message_buffer.py           (90 lines)
├── prompts.py                  (50 lines)
├── vectorstore.py              (90 lines)
├── requirements.txt            (130 packages)
├── Dockerfile                  (12 lines)
├── docker-compose.yml          (50 lines)
├── .env.example                (50 lines)
├── .gitignore                  (10 lines)
├── README.md                   (200 lines)
└── docs/                       (16 files)
```

**Total Application code**: ~480 lines

---

## Roadmap (Future Versions)

### Version 1.1.0 (Planned)

**Target**: Q2 2026

#### Planned Features
- [ ] Webhook signature validation
- [ ] Rate limiting for webhook endpoint
- [ ] Health check endpoint (`/health`)
- [ ] Metrics endpoint (`/metrics`)
- [ ] Admin endpoint for reindexing (`/admin/reindex`)
- [ ] Structured logging (JSON format)
- [ ] Redis authentication support
- [ ] Conversation memory TTL

#### Testing
- [ ] Unit tests for message extraction
- [ ] Unit tests for configuration
- [ ] Unit tests for metadata extraction
- [ ] Integration tests for RAG chain
- [ ] GitHub Actions CI/CD workflow

#### Documentation
- [ ] API reference (OpenAPI)
- [ ] Video tutorials
- [ ] Troubleshooting FAQ
- [ ] Performance tuning guide

---

### Version 1.2.0 (Planned)

**Target**: Q3 2026

#### Planned Features
- [ ] Multi-tenant support (multiple WhatsApp instances)
- [ ] Support for additional LLM providers (Anthropic, Gemini)
- [ ] Support for additional document formats (DOCX, MD)
- [ ] Image OCR for document scanning
- [ ] Voice message transcription
- [ ] User analytics and usage metrics
- [ ] Conversation export/import
- [ ] Custom response templates per use case

#### Infrastructure
- [ ] Kubernetes deployment manifests
- [ ] Helm chart
- [ ] Prometheus monitoring
- [ ] Grafana dashboards

---

### Version 2.0.0 (Future)

**Target**: Q4 2026

#### Major Changes
- [ ] Database-backed conversation history (PostgreSQL)
- [ ] Advanced RAG with re-ranking
- [ ] Fine-tuned embedding models
- [ ] Multi-language support
- [ ] Web UI for administration
- [ ] REST API for external integrations
- [ ] Plugin system for custom processors
- [ ] A/B testing for prompts

---

## Changelog Format

This project follows [Keep a Changelog](https://keepachangelog.com/) format:

```
## [Version] - [Date]

### Added
- New features

### Changed
- Changes to existing functionality

### Deprecated
- Soon-to-be removed features

### Removed
- Removed features

### Fixed
- Bug fixes

### Security
- Security improvements

### Breaking Changes
- Changes that break backward compatibility
```

---

## Upgrade Guide

### Upgrading to 1.0.0

**From scratch:**
```bash
git clone https://github.com/GabrielDLobo/05-WhatsappAIBot.git
cd 05-WhatsappAIBot
cp .env.example .env
# Edit .env
docker compose up --build
```

**From previous versions:**
- No previous versions exist (1.0.0 is initial release)

---

## Versioning Policy

This project follows [Semantic Versioning](https://semver.org/):

- **MAJOR** version for incompatible API changes
- **MINOR** version for backward-compatible functionality additions
- **PATCH** version for backward-compatible bug fixes

**Example:** `1.2.3`
- `1` = Major version
- `2` = Minor version
- `3` = Patch version

---

## Release Process

### Pre-Release Checklist

- [ ] All tests passing
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Version number updated in all files
- [ ] Dependencies updated
- [ ] Security review completed
- [ ] Performance testing completed

### Release Steps

1. Update version numbers
2. Update CHANGELOG.md
3. Commit changes
4. Create git tag: `git tag -a v1.0.0 -m "Release v1.0.0"`
5. Push tag: `git push origin v1.0.0`
6. Create GitHub Release
7. Announce release

---

## Contributors

### Core Team

- **Gabriel D. Lobo** - Initial work and architecture

### Acknowledgments

- EvolutionAPI team for WhatsApp integration
- LangChain team for RAG framework
- OpenAI and Groq for LLM APIs
- HuggingFace for embedding models
- ChromaDB for vector storage

---

## License

No license file is included by default. Add a license if you plan to distribute or use this project commercially.

For more information, see [Choose a License](https://choosealicense.com/).

---

## Contact & Support

- **Issues**: [GitHub Issues](https://github.com/GabrielDLobo/05-WhatsappAIBot/issues)
- **Discussions**: [GitHub Discussions](https://github.com/GabrielDLobo/05-WhatsappAIBot/discussions)
- **Documentation**: [docs/](index.md)

---

## Next Steps

→ [Contributing Guide](contributing.md) - How to contribute
→ [Overview](overview.md) - Project features
→ [Installation](installation.md) - Setup guide
