"""WhatsApp AI Bot - FastAPI webhook receiver for Evolution API."""

from typing import Dict, Any
from fastapi import FastAPI, Request

from message_buffer import buffer_message


app = FastAPI(
    title="PythonChatBR",
    description="Webhook receiver for WhatsApp messages via Evolution API",
    version="1.0.0"
)


def _extract_message(data: Dict[str, Any]) -> Dict[str, str]:
    """Extract chat id and message text from different Evolution payload shapes."""
    payload = data.get('data') or {}
    key = payload.get('key') or {}
    message_obj = payload.get('message') or {}

    chat_id = key.get('remoteJid')
    message_text = (
        message_obj.get('conversation')
        or (message_obj.get('extendedTextMessage') or {}).get('text')
        or (message_obj.get('imageMessage') or {}).get('caption')
        or ''
    )

    return {
        'chat_id': chat_id,
        'message': message_text.strip(),
    }


@app.post('/webhook')
async def webhook(request: Request) -> Dict[str, str]:
    """Webhook endpoint for receiving WhatsApp messages from Evolution API."""
    try:
        data = await request.json()
        event = data.get('event')

        if event and event != 'MESSAGES_UPSERT':
            return {'status': 'ignored', 'reason': f'event_not_supported:{event}'}

        extracted = _extract_message(data)
        chat_id = extracted['chat_id']
        message = extracted['message']
        print(f"Mensagem recebida de {chat_id}: {message}")

        # Process only individual chats (exclude groups with '@g.us')
        if chat_id and message and '@g.us' not in chat_id:
            await buffer_message(chat_id=chat_id, message=message)

        return {'status': 'ok', 'chat_id': chat_id, 'message_received': bool(message)}

    except Exception as e:
        print(f"Error in webhook: {e}")
        return {'status': 'error', 'detail': str(e)}
