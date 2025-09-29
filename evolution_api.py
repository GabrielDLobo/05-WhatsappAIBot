"""Evolution API integration for WhatsApp message operations."""

from typing import Optional
import requests
import logging

from config import (
    EVOLUTION_API_URL,
    EVOLUTION_INSTANCE_NAME,
    EVOLUTION_AUTHENTICATION_API_KEY,
)

logger = logging.getLogger(__name__)


def send_whatsapp_message(number: str, text: str) -> Optional[requests.Response]:
    """Send a text message to a WhatsApp number using Evolution API."""
    url = f'{EVOLUTION_API_URL}/message/sendText/{EVOLUTION_INSTANCE_NAME}'

    headers = {
        'apikey': EVOLUTION_AUTHENTICATION_API_KEY,
        'Content-Type': 'application/json'
    }

    payload = {
        'number': number,
        'text': text,
    }

    logger.info(f"Sending WhatsApp message to {number}: {text[:50]}...")

    try:
        response = requests.post(
            url=url,
            json=payload,
            headers=headers,
        )

        if response.status_code == 200:
            logger.info(f"Message sent successfully to {number}")
        else:
            logger.warning(f"Unexpected response status {response.status_code} for {number}")

        return response

    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to send message to {number}: {str(e)}")
        return None
