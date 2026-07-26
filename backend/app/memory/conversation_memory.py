"""Conversation memory manager for maintaining session state."""

import logging
from datetime import datetime, timedelta
from collections import OrderedDict
from typing import Optional

from app.core.config import settings
from app.models.schemas import ConversationMessage

logger = logging.getLogger("delivery_agent")


class ConversationMemoryManager:
    """Manages conversation history and session state."""

    def __init__(self):
        self._sessions: OrderedDict[str, dict] = OrderedDict()
        self._max_history = settings.MAX_CONVERSATION_HISTORY
        self._timeout = timedelta(minutes=settings.SESSION_TIMEOUT_MINUTES)
        logger.info("ConversationMemoryManager initialized")

    def get_session(self, session_id: str) -> dict:
        """Get or create a session."""
        self._cleanup_expired()

        if session_id not in self._sessions:
            self._sessions[session_id] = {
                "messages": [],
                "created_at": datetime.utcnow(),
                "last_active": datetime.utcnow(),
                "metadata": {},
            }
            logger.info(f"Created new session: {session_id}")

        session = self._sessions[session_id]
        session["last_active"] = datetime.utcnow()
        return session

    def add_message(self, session_id: str, role: str, content: str, metadata: dict = None):
        """Add a message to session history."""
        session = self.get_session(session_id)
        message = ConversationMessage(
            role=role,
            content=content,
            metadata=metadata or {},
        )
        session["messages"].append(message)

        # Trim history if needed
        if len(session["messages"]) > self._max_history:
            session["messages"] = session["messages"][-self._max_history:]

        logger.debug(f"Added {role} message to session {session_id}")

    def get_history(self, session_id: str, limit: int = None) -> list[ConversationMessage]:
        """Get conversation history for a session."""
        session = self.get_session(session_id)
        messages = session["messages"]
        if limit:
            messages = messages[-limit:]
        return messages

    def get_context_string(self, session_id: str, limit: int = 6) -> str:
        """Get conversation history as a formatted string for LLM context."""
        messages = self.get_history(session_id, limit)
        if not messages:
            return "No previous conversation."

        lines = []
        for msg in messages:
            role_label = "User" if msg.role == "user" else "Assistant"
            lines.append(f"{role_label}: {msg.content[:500]}")
        return "\n".join(lines)

    def update_metadata(self, session_id: str, key: str, value):
        """Update session metadata."""
        session = self.get_session(session_id)
        session["metadata"][key] = value

    def get_all_sessions(self) -> list[dict]:
        """Get summary of all active sessions."""
        self._cleanup_expired()
        return [
            {
                "session_id": sid,
                "message_count": len(s["messages"]),
                "created_at": s["created_at"].isoformat(),
                "last_active": s["last_active"].isoformat(),
            }
            for sid, s in self._sessions.items()
        ]

    def delete_session(self, session_id: str):
        """Delete a specific session."""
        if session_id in self._sessions:
            del self._sessions[session_id]
            logger.info(f"Deleted session: {session_id}")

    def _cleanup_expired(self):
        """Remove expired sessions."""
        now = datetime.utcnow()
        expired = [
            sid for sid, s in self._sessions.items()
            if now - s["last_active"] > self._timeout
        ]
        for sid in expired:
            del self._sessions[sid]
            logger.info(f"Expired session removed: {sid}")
