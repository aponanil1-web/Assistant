"""
Infinity AI — Conversation Memory
Manages conversation history and context for the AI agent.
"""

import json
import os
import time
from config.settings import BASE_DIR


class ConversationMemory:
    """Manages conversation history with persistence."""

    def __init__(self, max_messages: int = 30):
        self.max_messages = max_messages
        self.messages: list[dict] = []
        self.session_start = time.time()
        self._memory_file = BASE_DIR / "temp" / "memory.json"

    def add(self, role: str, content: str):
        """Add a message to conversation history."""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": time.time(),
        })
        # Trim to max
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]

    def get_messages(self) -> list[dict]:
        """Get messages formatted for API call (without timestamps)."""
        return [
            {"role": m["role"], "content": m["content"]}
            for m in self.messages
        ]

    def get_recent(self, n: int = 10) -> list[dict]:
        """Get the N most recent messages."""
        return self.get_messages()[-n:]

    def clear(self):
        """Clear all conversation history."""
        self.messages = []

    def save(self):
        """Save conversation to disk."""
        try:
            data = {
                "session_start": self.session_start,
                "messages": self.messages,
            }
            with open(self._memory_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[Memory] Save error: {e}")

    def load(self):
        """Load conversation from disk."""
        try:
            if self._memory_file.exists():
                with open(self._memory_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.messages = data.get("messages", [])
                self.session_start = data.get("session_start", time.time())
        except Exception as e:
            print(f"[Memory] Load error: {e}")

    def get_summary(self) -> str:
        """Get a brief summary of the conversation."""
        count = len(self.messages)
        user_msgs = sum(1 for m in self.messages if m["role"] == "user")
        return f"Session: {user_msgs} user messages, {count - user_msgs} assistant replies"

    @property
    def is_empty(self) -> bool:
        return len(self.messages) == 0
