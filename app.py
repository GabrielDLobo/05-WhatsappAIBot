"""WhatsApp AI Bot - FastAPI webhook receiver for Evolution API."""

from typing import Dict, Any
from fastapi import FastAPI, Request

from message_buffer import buffer_message


app = FastAPI(
    title="PythonChatBR",
    description="Webhook receiver for WhatsApp messages via Evolution API",
    version="1.0.0"
)


@app.post('/webhook')
async def webhook(request: Request) -> Dict[str, str]:
    """Webhook endpoint for receiving WhatsApp messages from Evolution API."""
    try:
        data = await request.json()

        chat_id = data.get('data').get('key').get('remoteJid')
        message = data.get('data').get('message').get('conversation')
        print(f"Mensagem recebida de {chat_id}: {message}")

        # Process only individual chats (exclude groups with '@g.us')
        if chat_id and message and not '@g.us' in chat_id:
            await buffer_message(chat_id=chat_id, message=message)

        print(f"Mensagem recebida de {chat_id}: {message}")
        return {'status': 'ok', 'chat_id': chat_id, 'message_received': bool(message)}
    
    except Exception as e:
        """Error log"""
        print(f"Error in webhook: {e}")
        return {'status': 'error', 'detail': str(e)}
