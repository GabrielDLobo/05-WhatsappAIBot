"""Message buffering system with debounce mechanism for WhatsApp messages."""

import asyncio
from typing import Dict
import redis.asyncio as redis
from collections import defaultdict
import logging

from config import REDIS_URL, BUFFER_KEY_SUFIX, DEBOUNCE_SECONDS, BUFFER_TTL
from evolution_api import send_whatsapp_message
from chains import get_conversational_rag_chain

logger = logging.getLogger(__name__)

redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)
conversational_rag_chain = get_conversational_rag_chain()
DEFAULT_SAFE_RESPONSE = (
    'Nao consegui localizar base suficiente para responder com seguranca agora. '
    'Reformule sua pergunta indicando tema da CLT (ex.: ferias, rescisao, horas extras).'
)

# Track active debounce tasks for each chat
debounce_tasks: Dict[str, asyncio.Task] = defaultdict(asyncio.Task)


def log(*args) -> None:
    """Simple logging function for buffer operations."""
    print('[BUFFER]', *args)


async def buffer_message(chat_id: str, message: str) -> None:
    """Add message to buffer and trigger debounce processing."""
    buffer_key = f'{chat_id}{BUFFER_KEY_SUFIX}'

    await redis_client.rpush(buffer_key, message)
    await redis_client.expire(buffer_key, int(BUFFER_TTL))

    log(f'Mensagem adicionada ao buffer de {chat_id}: {message}')

    # Cancel existing debounce task and start new one
    if debounce_tasks.get(chat_id):
        debounce_tasks[chat_id].cancel()
        log(f'Debounce resetado para {chat_id}')

    debounce_tasks[chat_id] = asyncio.create_task(handle_debounce(chat_id))


async def handle_debounce(chat_id: str) -> None:
    """Handle debounce delay and process buffered messages."""
    try:
        log(f'Iniciando debounce para {chat_id}')

        await asyncio.sleep(float(DEBOUNCE_SECONDS))

        buffer_key = f'{chat_id}{BUFFER_KEY_SUFIX}'
        messages = await redis_client.lrange(buffer_key, 0, -1)

        full_message = ' '.join(messages).strip()

        ai_response = DEFAULT_SAFE_RESPONSE

        if full_message:
            log(f'Enviando mensagem agrupada para {chat_id}: {full_message}')
            try:
                ai_result = conversational_rag_chain.invoke(
                    input={'input': full_message},
                    config={'configurable': {'session_id': chat_id}},
                )
                ai_response = (ai_result.get('answer') or '').strip() or DEFAULT_SAFE_RESPONSE
            except Exception as chain_error:
                logger.exception('Erro ao gerar resposta para %s: %s', chat_id, chain_error)

        number = chat_id if '@s.whatsapp.net' in chat_id else chat_id.split('@')[0] + '@s.whatsapp.net'

        send_whatsapp_message(
            number=number,
            text=ai_response,
        )

        await redis_client.delete(buffer_key)

    except asyncio.CancelledError:
        log(f'Debounce cancelado para {chat_id}')
        raise