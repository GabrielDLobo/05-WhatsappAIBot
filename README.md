# AI Chatbot for WhatsApp using EvolutionAPI


This project is a WhatsApp chatbot built with:

- [EvolutionAPI](https://doc.evolution-api.com/v2/pt/get-started/introduction) for WhatsApp integration
- [FastAPI](https://fastapi.tiangolo.com/) for building the API
- [LangChain](https://www.langchain.com/) for managing AI-driven conversations 
- [OpenAi](https://platform.openai.com/) from models OR
- [Groq](https://console.groq.com/docs/models) from models 
- [Docker and Docker Compose] for simplified deployment

---

## How to run the project

1. **Clone the repository:**

```bash
git clone https://github.com/GabrielDLobo/05-WhatsappAIBot.git
cd whatsapp_ai_bot
```

2. **Create your `.env` file from `.env.example`**

Copy the example file and edit it with your keys:

```bash
cp .env.example .env
```

Edit the `.env` file and add the following values:

- `OPENAI_API_KEY` or `GROQ_API_KEY` (your OpenAI or GROQ API key)  
- `AUTHENTICATION_API_KEY` (EvolutionAPI authentication key)  
- `EVOLUTION_INSTANCE_NAME` (name of the instance in EvolutionAPI)  

⚠️ The value of `EVOLUTION_INSTANCE_NAME` must match exactly the name of the instance created in the EvolutionAPI dashboard at:

[http://localhost:8080/manager](http://localhost:8080/manager)

This dashboard is where you add and connect a new WhatsApp instance and define its name.

3. **Add documents for RAG (Retrieval-Augmented Generation):**

Place the documents you want to use for RAG-based search in the folder:

```
rag_files/
```

Files in this folder will be automatically vectorized and used in AI responses.

4. **Customize prompts in `.env`:**

Before starting the containers, adjust the following prompts according to your application's context:

- `AI_CONTEXTUALIZE_PROMPT` (used to generate context based on user messages)  
- `AI_SYSTEM_PROMPT` (defines the assistant’s behavior and role)  

These variables are essential for the chatbot to respond appropriately to your specific use case.

⚠️ This step must be completed **before** starting the containers.

5. **Start the containers with Docker Compose:**

```bash
docker-compose up --build
```

6. **Access the EvolutionAPI dashboard:**

The EvolutionAPI dashboard will be available at: [http://localhost:8080/manager](http://localhost:8080/manager)

Use the dashboard to add and manage your instances.

7. **Connect the WhatsApp instance and configure the webhook:**

After connecting your instance to WhatsApp, go to the instance settings in the EvolutionAPI dashboard and:

- Add the following webhook:

```
http://bot:8000/webhook
```

- Enable the event `MESSAGES_UPSERT`

---

# Project Images

![alt text](</media/1.png>)
![alt text](</media/2.png>)
![alt text](</media/3.png>)