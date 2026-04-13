# Deployment

This guide covers deploying the WhatsApp AI Bot project to production environments.

## Deployment Overview

```mermaid
flowchart TD
    A[Prepare Environment] --> B[Configure Production Settings]
    B --> C[Set Up Infrastructure]
    C --> D[Deploy Services]
    D --> E[Configure EvolutionAPI]
    E --> F[Verify Deployment]
    F --> G[Monitor & Maintain]
```

---

## Production Requirements

### Infrastructure Requirements

| Component | Specification | Purpose |
|-----------|--------------|---------|
| **Server** | 2+ CPU cores, 4GB+ RAM | Run all Docker containers |
| **Storage** | 20GB+ SSD | Database, vector store, logs |
| **Network** | Stable internet, static IP | WhatsApp and API connectivity |
| **OS** | Ubuntu 22.04 LTS or equivalent | Docker host |

### Software Requirements

- Docker 20.10+
- Docker Compose v2+
- Git 2.30+
- Nginx (optional, for reverse proxy)

---

## Deployment Preparation

### Step 1: Server Setup

#### Install Docker on Ubuntu

```bash
# Update package index
sudo apt update

# Install prerequisites
sudo apt install -y ca-certificates curl gnupg lsb-release

# Add Docker GPG key
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Add Docker repository
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add user to docker group (optional, avoid sudo)
sudo usermod -aG docker $USER
newgrp docker

# Verify installation
docker --version
docker compose version
```

#### Enable Docker Service

```bash
sudo systemctl enable docker
sudo systemctl start docker
```

---

### Step 2: Clone Repository

```bash
# Create deployment directory
sudo mkdir -p /opt/whatsapp-bot
sudo chown $USER:$USER /opt/whatsapp-bot
cd /opt/whatsapp-bot

# Clone repository
git clone https://github.com/GabrielDLobo/05-WhatsappAIBot.git .
```

---

### Step 3: Configure Production Environment

#### Create Production `.env` File

```bash
cp .env.example .env
nano .env
```

#### Production Configuration

```env
# ======================
# LLM Provider
# ======================
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-proj-YOUR_PRODUCTION_KEY
OPENAI_MODEL_NAME=gpt-4o-mini
OPENAI_MODEL_TEMPERATURE=0.0

# ======================
# Embeddings
# ======================
EMBEDDING_PROVIDER=huggingface
HUGGINGFACE_EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

# ======================
# AI Prompts
# ======================
AI_CONTEXTUALIZE_PROMPT='Dado um historico de conversa e a pergunta mais recente do usuario, formule uma pergunta independente sem responder.'

AI_SYSTEM_PROMPT='Voce e um agente de triagem trabalhista focado em CLT para respostas informativas. Use somente o contexto recuperado para responder. Nao invente leis, artigos, incisos, sumulas ou jurisprudencia. Se houver ambiguidade, faca ate 2 perguntas curtas de clarificacao antes da orientacao final. Sempre que houver base, cite artigos e incisos. Se nao houver base suficiente, diga explicitamente que nao encontrou fundamento na base disponivel e recomende consulta com advogado trabalhista ou sindicato. Nunca se apresente como advogado e nao redija peticoes, defesas ou estrategia processual. Contexto recuperado: {context}'

# ======================
# EvolutionAPI
# ======================
EVOLUTION_API_URL=http://evolution-api:8080
EVOLUTION_INSTANCE_NAME=production-bot
AUTHENTICATION_API_KEY=YOUR_PRODUCTION_AUTH_KEY

# ======================
# Database
# ======================
DATABASE_ENABLED=true
DATABASE_PROVIDER=postgresql
DATABASE_CONNECTION_URI=postgresql://postgres:SECURE_PASSWORD@postgres:5432/evolution?schema=public
DATABASE_CONNECTION_CLIENT_NAME=evolution_exchange
DATABASE_SAVE_DATA_INSTANCE=true
DATABASE_SAVE_DATA_NEW_MESSAGE=true
DATABASE_SAVE_MESSAGE_UPDATE=true
DATABASE_SAVE_DATA_CONTACTS=true
DATABASE_SAVE_DATA_CHATS=true
DATABASE_SAVE_DATA_LABELS=true
DATABASE_SAVE_DATA_HISTORIC=true

# ======================
# Cache
# ======================
CACHE_REDIS_ENABLED=true
CACHE_REDIS_URI=redis://redis:6379/6
CACHE_REDIS_PREFIX_KEY=evolution
CACHE_REDIS_SAVE_INSTANCES=false
CACHE_LOCAL_ENABLED=false

# ======================
# RAG
# ======================
VECTOR_STORE_PATH=vectorstore
RAG_FILES_DIR=rag_files

# ======================
# Message Buffer
# ======================
BUFFER_KEY_SUFIX=_msg_buffer
DEBOUNCE_SECONDS=10
BUFFER_TTL=300
```

#### Security Checklist for `.env`

- [ ] Use strong, unique API keys
- [ ] Set strong PostgreSQL password
- [ ] Verify no test/development keys remain
- [ ] Ensure `.env` is in `.gitignore`
- [ ] Set proper file permissions: `chmod 600 .env`

---

### Step 4: Add RAG Documents

```bash
# Create rag_files directory (if not exists)
mkdir -p rag_files

# Add CLT documents
cp /path/to/clt-consolidated.pdf rag_files/
cp /path/to/company-policies.pdf rag_files/
cp /path/to/labor-faqs.txt rag_files/

# Verify files
ls -la rag_files/
```

**Recommended Documents:**
- Consolidated CLT text (PDF)
- Company HR policies
- Labor law FAQs
- Collective bargaining agreements
- Internal guidelines

---

### Step 5: Update Docker Compose for Production

#### Production `docker-compose.yml`

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  evolution-api:
    container_name: evolution_api
    image: atendai/evolution-api:v2.1.1
    restart: always
    ports:
      - "127.0.0.1:8080:8080"  # Bind to localhost only
    env_file:
      - .env
    volumes:
      - evolution_instances:/evolution/instances
    depends_on:
      - postgres
      - redis
    networks:
      - bot-network
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  postgres:
    container_name: postgres
    image: postgres:15
    command: ["postgres", "-c", "max_connections=1000"]
    restart: always
    ports:
      - "127.0.0.1:5432:5432"  # Bind to localhost only
    environment:
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD:-SecureP@ssw0rd}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - bot-network
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  redis:
    image: redis:latest
    container_name: redis
    command: >
      redis-server --port 6379 --appendonly yes
    volumes:
      - redis:/data
    ports:
      - "127.0.0.1:6379:6379"  # Bind to localhost only
    networks:
      - bot-network
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  bot:
    build: .
    container_name: bot
    ports:
      - "8000:8000"  # Expose to public
    env_file:
      - .env
    depends_on:
      - evolution-api
      - redis
    restart: always
    volumes:
      - ./vectorstore_data:/app/vectorstore
      - ./rag_files:/app/rag_files
    networks:
      - bot-network
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

volumes:
  evolution_instances:
  postgres_data:
  redis:

networks:
  bot-network:
    driver: bridge
```

**Key Changes for Production:**
- ✅ Internal services bound to `127.0.0.1` only
- ✅ Log rotation configured (prevent disk fill)
- ✅ Custom network for isolation
- ✅ Strong PostgreSQL password
- ✅ Only bot port (8000) publicly accessible

---

### Step 6: Deploy Services

#### Build and Start

```bash
# Build images
docker compose -f docker-compose.prod.yml build

# Start services in background
docker compose -f docker-compose.prod.yml up -d

# Verify services
docker compose -f docker-compose.prod.yml ps
```

**Expected Output:**
```
NAME                STATUS              PORTS
bot                 Up                  0.0.0.0:8000->8000/tcp
evolution_api       Up                  127.0.0.1:8080->8080/tcp
postgres            Up                  127.0.0.1:5432->5432/tcp
redis               Up                  127.0.0.1:6379->6379/tcp
```

#### Check Logs

```bash
# View all logs
docker compose -f docker-compose.prod.yml logs -f

# View specific service
docker compose -f docker-compose.prod.yml logs -f bot
```

---

### Step 7: Configure EvolutionAPI

#### Access EvolutionAPI Manager

```bash
# If accessing from same machine
http://localhost:8080/manager

# If accessing remotely (requires SSH tunnel or public exposure)
http://YOUR_SERVER_IP:8080/manager
```

#### Create Production Instance

1. Click **"Create Instance"**
2. Instance name: `production-bot` (must match `EVOLUTION_INSTANCE_NAME`)
3. Connection type: QR Code
4. Click **"Create"**

#### Connect WhatsApp

1. Scan QR code with WhatsApp
2. Wait for connection confirmation
3. Verify status shows "connected"

#### Configure Webhook

1. Navigate to instance settings
2. Set webhook URL:
   ```
   http://bot:8000/webhook
   ```
3. Enable event: `MESSAGES_UPSERT`
4. Save configuration

---

### Step 8: Set Up Reverse Proxy (Recommended)

#### Install Nginx

```bash
sudo apt install -y nginx
```

#### Configure Nginx

**File**: `/etc/nginx/sites-available/whatsapp-bot`

```nginx
server {
    listen 80;
    server_name bot.yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support (if needed)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # Rate limiting
    location /webhook {
        limit_req zone=webhook burst=20 nodelay;
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# Rate limiting zone
limit_req_zone $binary_remote_addr zone=webhook:10m rate=10r/s;
```

#### Enable Site

```bash
# Create symbolic link
sudo ln -s /etc/nginx/sites-available/whatsapp-bot /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx
```

#### Add TLS with Let's Encrypt

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d bot.yourdomain.com

# Auto-renewal is configured automatically
```

**Update EvolutionAPI Webhook:**
```
https://bot.yourdomain.com/webhook
```

---

## Monitoring & Maintenance

### Set Up Health Checks

#### Health Check Script

**File**: `healthcheck.sh`

```bash
#!/bin/bash

echo "=== WhatsApp Bot Health Check ==="
echo "Date: $(date)"
echo ""

# Check Docker containers
echo "Docker Containers:"
docker compose -f docker-compose.prod.yml ps
echo ""

# Check bot endpoint
echo "Bot Endpoint:"
curl -s -o /dev/null -w "HTTP Status: %{http_code}\n" http://localhost:8000/docs
echo ""

# Check Redis
echo "Redis:"
docker exec redis redis-cli ping
echo ""

# Check PostgreSQL
echo "PostgreSQL:"
docker exec postgres pg_isready
echo ""

# Disk usage
echo "Disk Usage:"
df -h / | tail -1
echo ""

# Memory usage
echo "Memory Usage:"
free -h
echo ""

echo "=== Health Check Complete ==="
```

**Make executable:**
```bash
chmod +x healthcheck.sh
```

**Run manually:**
```bash
./healthcheck.sh
```

---

### Automated Monitoring with Cron

```bash
# Edit crontab
crontab -e

# Add health check every hour
0 * * * * /opt/whatsapp-bot/healthcheck.sh >> /var/log/bot-healthcheck.log 2>&1

# Restart services daily at 3 AM (optional)
0 3 * * * docker compose -f /opt/whatsapp-bot/docker-compose.prod.yml restart
```

---

### Log Management

#### View Logs

```bash
# Bot logs
docker compose -f docker-compose.prod.yml logs -f bot --tail=100

# EvolutionAPI logs
docker compose -f docker-compose.prod.yml logs -f evolution-api --tail=100

# All logs
docker compose -f docker-compose.prod.yml logs -f
```

#### Log Rotation

Already configured in `docker-compose.prod.yml`:
```yaml
logging:
  driver: "json-file"
  options:
    max-size: "10m"
    max-file: "3"
```

This limits each log file to 10MB and keeps 3 files (30MB total per service).

---

### Backup Procedures

#### Backup Volumes

```bash
# Create backup directory
mkdir -p /opt/whatsapp-bot/backups

# Backup timestamp
BACKUP_DATE=$(date +%Y%m%d_%H%M%S)

# Backup PostgreSQL
docker exec postgres pg_dump -U postgres evolution > /opt/whatsapp-bot/backups/postgres_${BACKUP_DATE}.sql

# Backup volumes
docker run --rm -v evolution_api_evolution_instances:/data -v /opt/whatsapp-bot/backups:/backup alpine tar -czf /backup/evolution_instances_${BACKUP_DATE}.tar.gz -C /data .
docker run --rm -v evolution_api_postgres_data:/data -v /opt/whatsapp-bot/backups:/backup alpine tar -czf /backup/postgres_data_${BACKUP_DATE}.tar.gz -C /data .
docker run --rm -v evolution_api_redis:/data -v /opt/whatsapp-bot/backups:/backup alpine tar -czf /backup/redis_${BACKUP_DATE}.tar.gz -C /data .

# Backup vector store
tar -czf /opt/whatsapp-bot/backups/vectorstore_${BACKUP_DATE}.tar.gz vectorstore_data/

# Backup RAG files
tar -czf /opt/whatsapp-bot/backups/rag_files_${BACKUP_DATE}.tar.gz rag_files/

# Backup .env (secure location)
cp .env /opt/whatsapp-bot/backups/env_${BACKUP_DATE}.bak
chmod 600 /opt/whatsapp-bot/backups/env_${BACKUP_DATE}.bak
```

#### Automated Backup Script

**File**: `backup.sh`

```bash
#!/bin/bash

BACKUP_DIR="/opt/whatsapp-bot/backups"
BACKUP_DATE=$(date +%Y%m%d_%H%M%S)
RETENTION_DAYS=30

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup PostgreSQL
docker exec postgres pg_dump -U postgres evolution > $BACKUP_DIR/postgres_${BACKUP_DATE}.sql

# Backup volumes
for volume in evolution_instances postgres_data redis; do
    docker run --rm \
        -v evolution_api_${volume}:/data \
        -v $BACKUP_DIR:/backup \
        alpine tar -czf /backup/${volume}_${BACKUP_DATE}.tar.gz -C /data .
done

# Backup vector store and RAG files
tar -czf $BACKUP_DIR/vectorstore_${BACKUP_DATE}.tar.gz vectorstore_data/
tar -czf $BACKUP_DIR/rag_files_${BACKUP_DATE}.tar.gz rag_files/

# Remove old backups
find $BACKUP_DIR -name "*.tar.gz" -mtime +$RETENTION_DAYS -delete
find $BACKUP_DIR -name "*.sql" -mtime +$RETENTION_DAYS -delete

echo "Backup completed: $BACKUP_DATE"
```

**Add to crontab:**
```bash
# Daily backup at 2 AM
0 2 * * * /opt/whatsapp-bot/backup.sh >> /var/log/bot-backup.log 2>&1
```

---

### Update Procedures

#### Update Application Code

```bash
# Navigate to project directory
cd /opt/whatsapp-bot

# Pull latest changes
git pull origin main

# Rebuild and restart
docker compose -f docker-compose.prod.yml up -d --build

# Verify
docker compose -f docker-compose.prod.yml ps
```

#### Update EvolutionAPI

```bash
# Update docker-compose.yml with new image version
# Change: image: atendai/evolution-api:v2.1.1
# To:     image: atendai/evolution-api:v2.x.x

# Pull new image
docker compose -f docker-compose.prod.yml pull

# Restart EvolutionAPI
docker compose -f docker-compose.prod.yml restart evolution-api
```

#### Update RAG Documents

```bash
# Add new documents
cp /path/to/new-document.pdf rag_files/

# Clear vector store
rm -rf vectorstore_data/*

# Rebuild and restart
docker compose -f docker-compose.prod.yml up -d --build
```

---

## Troubleshooting Production Issues

### Service Won't Start

```bash
# Check Docker daemon
sudo systemctl status docker

# Check container logs
docker compose -f docker-compose.prod.yml logs bot

# Check port conflicts
sudo netstat -tulpn | grep :8000
sudo netstat -tulpn | grep :8080

# Check disk space
df -h

# Check memory
free -h
```

### Database Connection Issues

```bash
# Check PostgreSQL is running
docker compose -f docker-compose.prod.yml ps postgres

# Test connection
docker exec -it postgres pg_isready

# Check PostgreSQL logs
docker compose -f docker-compose.prod.yml logs postgres
```

### Redis Issues

```bash
# Check Redis is running
docker compose -f docker-compose.prod.yml ps redis

# Test connection
docker exec redis redis-cli ping

# Check Redis memory usage
docker exec redis redis-cli INFO memory
```

### Bot Not Responding

```bash
# Check bot logs
docker compose -f docker-compose.prod.yml logs bot

# Verify webhook configuration in EvolutionAPI Manager
# http://YOUR_SERVER:8080/manager

# Test webhook endpoint
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{"event": "MESSAGES_UPSERT", "data": {"key": {"remoteJid": "5511999999999@s.whatsapp.net"}, "message": {"conversation": "test"}}}'

# Check LLM API keys are valid
python -c "from config import OPENAI_API_KEY; print(OPENAI_API_KEY)"
```

---

## Scaling Considerations

### Horizontal Scaling

For high-traffic scenarios:

- **Multiple Bot Instances**: Run multiple bot containers with different instance names
- **Load Balancer**: Distribute webhook traffic across bot instances
- **Redis Cluster**: Use Redis Sentinel or Cluster for high availability
- **PostgreSQL Replication**: Set up read replicas for EvolutionAPI

### Vertical Scaling

- **Increase RAM**: For larger vector stores and embedding models
- **Increase CPU**: For faster LLM response processing
- **SSD Storage**: For faster database and vector store operations

---

## Security Hardening

### Firewall Configuration

```bash
# Allow only necessary ports
sudo ufw allow 22/tcp      # SSH
sudo ufw allow 80/tcp      # HTTP
sudo ufw allow 443/tcp     # HTTPS
sudo ufw enable

# Block direct access to internal services
sudo ufw deny 5432/tcp     # PostgreSQL
sudo ufw deny 6379/tcp     # Redis
sudo ufw deny 8080/tcp     # EvolutionAPI (access via SSH tunnel)
```

### SSH Tunnel for EvolutionAPI Manager

```bash
# From local machine
ssh -L 8080:localhost:8080 user@YOUR_SERVER_IP

# Access locally
http://localhost:8080/manager
```

### Regular Security Updates

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Update Docker images
docker compose -f docker-compose.prod.yml pull
docker compose -f docker-compose.prod.yml up -d
```

---

## Deployment Checklist

### Pre-Deployment

- [ ] Server meets hardware requirements
- [ ] Docker and Docker Compose installed
- [ ] Production `.env` configured with strong credentials
- [ ] RAG documents added to `rag_files/`
- [ ] `docker-compose.prod.yml` configured
- [ ] Firewall rules configured
- [ ] Backup procedures tested

### Deployment

- [ ] Repository cloned to server
- [ ] Services built and started
- [ ] EvolutionAPI instance created
- [ ] WhatsApp connected (QR code scanned)
- [ ] Webhook configured and tested
- [ ] Test message sent and response received
- [ ] Logs verified (no errors)

### Post-Deployment

- [ ] Reverse proxy configured (Nginx)
- [ ] TLS certificate installed
- [ ] Health checks configured
- [ ] Automated backups scheduled
- [ ] Monitoring alerts set up
- [ ] Documentation updated
- [ ] Team notified

---

## Next Steps

→ [Contributing Guide](contributing.md) - How to contribute to the project
→ [Release Notes](release-notes.md) - Version history and changelog
→ [Authentication & Security](authentication-security.md) - Security best practices
