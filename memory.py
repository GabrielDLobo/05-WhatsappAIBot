"""Conversation memory management using Redis for persistent chat history."""

from typing import Any
from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain_core.chat_history import BaseChatMessageHistory

from config import REDIS_URL


def get_session_history(session_id: str) -> BaseChatMessageHistory:
    """Get Redis-backed conversation history for a session."""
    return RedisChatMessageHistory(
        session_id=session_id,
        url=REDIS_URL,
    )
