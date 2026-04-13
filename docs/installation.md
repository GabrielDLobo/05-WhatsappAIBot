# Installation

This guide provides step-by-step instructions for installing and running the WhatsApp AI Bot project.

## Installation Overview

```mermaid
flowchart TD
    A[Clone Repository] --> B[Create .env File]
    B --> C[Add RAG Documents]
    C --> D[Build & Run Containers]
    D --> E[Configure EvolutionAPI]
    E --> F[Test Bot]
```

## Step 1: Clone the Repository

Clone the project from GitHub and navigate to the project directory:

```bash
git clone https://github.com/GabrielDLobo/05-WhatsappAIBot.git
cd 05-WhatsappAIBot
```

**Verify the structure:**
```bash
ls -la
```

Expected output should include:
```
app.py
chains.py
config.py
docker-compose.yml
Dockerfile
requirements.txt
.env.example
rag_files/
media/
```

## Step 2: Create Environment File

Copy the example environment file and customize it:

```bash
cp .env.example .env
```

### Edit `.env` File

Open `.env` in your preferred editor and configure the following **required** variables:

#### LLM Provider Selection

**For OpenAI:**
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-openai-key-here
OPENAI_MODEL_NAME=gpt-4o-mini
OPENAI_MODEL_TEMPERATURE=0
```

**For Groq:**
```env
LLM_PROVIDER=groq
GROQ_API_KEY=your-groq-key-here
GROQ_MODEL_NAME=openai/gpt-oss-120b
GROQ_MODEL_TEMPERATURE=0
```

#### Embedding Provider

```env
EMBEDDING_PROVIDER=huggingface
HUGGINGFACE_EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

#### EvolutionAPI Configuration

```env
EVOLUTION_API_URL=http://evolution-api:8080
EVOLUTION_INSTANCE_NAME=YOUR_INSTANCE_NAME
AUTHENTICATION_API_KEY=YOUR_AUTH_API_KEY
```

> **Important**: `EVOLUTION_INSTANCE_NAME` must exactly match the instance name you create in EvolutionAPI Manager.

#### Prompts Configuration

```env
AI_CONTEXTUALIZE_PROMPT='Dado um historico de conversa e a pergunta mais recente do usuario, formule uma pergunta independente sem responder.'

AI_SYSTEM_PROMPT='Voce e um agente de triagem trabalhista focado em CLT para respostas informativas. Use somente o contexto recuperado para responder...'
```

> **Security Note**: Never commit `.env` to version control. It's already in `.gitignore`.

## Step 3: Add RAG Documents (Optional)

Place your CLT documents in the `rag_files/` directory:

```bash
# Example: Add CLT PDF documents
cp /path/to/clt-consolidated.pdf rag_files/
cp /path/to/company-policies.pdf rag_files/
```

**Supported formats:**
- `.pdf` - PDF documents
- `.txt` - Plain text files

**File naming tip**: Include topic keywords for better metadata extraction:
- `clt_ferias.pdf` (vacation)
- `clt_rescisao.pdf` (termination)
- `clt_jornada.pdf` (working hours)

## Step 4: Build and Run Containers

### Start All Services

```bash
docker compose up --build
```

**Flags explanation:**
- `--build`: Rebuild images before starting
- Run in background: Add `-d` flag

### Verify Services Are Running

```bash
docker compose ps
```

Expected output:
```
NAME                STATUS              PORTS
bot                 Up                  0.0.0.0:8000->8000/tcp
evolution_api       Up                  0.0.0.0:8080->8080/tcp
postgres            Up                  0.0.0.0:5432->5432/tcp
redis               Up                  0.0.0.0:6379->6379/tcp
```

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f bot
docker compose logs -f evolution-api
```

## Step 5: Configure EvolutionAPI

### Access EvolutionAPI Manager

Open your browser and navigate to:

```
http://localhost:8080/manager
```

### Create a New Instance

1. Click **"Create Instance"** or **"Add Instance"**
2. Enter the instance name (must match `EVOLUTION_INSTANCE_NAME` in `.env`)
3. Select connection type (QR Code recommended)
4. Click **"Create"**

### Connect WhatsApp

1. After creating the instance, a QR code will be displayed
2. Open WhatsApp on your phone
3. Go to **Settings > Linked Devices > Link a Device**
4. Scan the QR code
5. Wait for connection confirmation

### Configure Webhook

In the instance settings:

1. Navigate to **Webhook** configuration
2. Set the webhook URL:
   ```
   http://bot:8000/webhook
   ```
   > **Note**: Use `bot` (container name) not `localhost` because EvolutionAPI calls the bot from within the Docker network.

3. Enable the event:
   ```
   MESSAGES_UPSERT
   ```

4. Save the configuration

### Verify Webhook

Send a test message to the connected WhatsApp number. Check bot logs:

```bash
docker compose logs -f bot
```

You should see:
```
Mensagem recebida de <phone_number>: <message_text>
```

## Step 6: Test the Bot

### Send a Test Message

1. Open WhatsApp on your phone
2. Send a message to the bot's number, e.g.:
   ```
   Quantos dias de férias eu tenho direito?
   ```

3. Wait for the response (typically 2-5 seconds)

### Expected Behavior

- Bot should respond with CLT-based information
- Response should cite relevant articles (e.g., Art. 129 CLT)
- If no documents are loaded, bot will provide a safe fallback response

### Troubleshooting Quick Check

If the bot doesn't respond:

```bash
# Check bot logs
docker compose logs bot

# Check EvolutionAPI logs
docker compose logs evolution-api

# Verify webhook is configured
# Visit: http://localhost:8080/manager
```

## Post-Installation Verification

### Checklist

- [ ] All containers running (`docker compose ps`)
- [ ] EvolutionAPI Manager accessible (`http://localhost:8080/manager`)
- [ ] WhatsApp instance connected (QR code scanned)
- [ ] Webhook configured (`http://bot:8000/webhook`)
- [ ] `MESSAGES_UPSERT` event enabled
- [ ] Test message sent and response received
- [ ] RAG documents loaded (if added)

### Health Check Endpoints

```bash
# Check bot is responding
curl http://localhost:8000/docs

# Should return FastAPI Swagger UI documentation
```

## Common Installation Issues

### Issue: Port Already in Use

**Error**: Port 8080 or 8000 already in use

**Solution**: Change the port mapping in `docker-compose.yml`:
```yaml
ports:
  - "8081:8080"  # Change host port to 8081
```

### Issue: Docker Build Fails

**Error**: Package installation fails during build

**Solution**: 
```bash
# Clear Docker cache
docker system prune -a

# Rebuild without cache
docker compose build --no-cache
```

### Issue: EvolutionAPI Instance Not Connecting

**Error**: QR code doesn't appear or connection fails

**Solution**:
1. Check EvolutionAPI logs: `docker compose logs evolution-api`
2. Verify PostgreSQL is running: `docker compose ps postgres`
3. Restart EvolutionAPI: `docker compose restart evolution-api`

### Issue: Bot Doesn't Receive Messages

**Error**: Messages sent to bot don't trigger responses

**Solution**:
1. Verify webhook URL is exactly: `http://bot:8000/webhook`
2. Check `EVOLUTION_INSTANCE_NAME` matches exactly
3. Ensure `MESSAGES_UPSERT` event is enabled
4. Verify `AUTHENTICATION_API_KEY` is correct

## Stopping the Project

### Stop All Services

```bash
docker compose down
```

### Stop and Remove Volumes

```bash
# Warning: This removes all data (database, vector store, etc.)
docker compose down -v
```

### Stop and Keep Data

```bash
# Recommended: Keeps all persistent data
docker compose down
```

## Next Steps

After successful installation:

→ [Configuration Guide](configuration.md) - Detailed environment variable reference
→ [EvolutionAPI Setup](deployment.md#step-7-configure-evolutionapi) - Instance and webhook details
→ [Development Guide](development.md) - For customizing the code
