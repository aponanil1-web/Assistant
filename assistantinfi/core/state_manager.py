"""
Infinity AI — State Manager
Manages all system states and transitions for the assistant.
"""

import time
from enum import Enum
from typing import Callable


class SystemState(Enum):
    """All possible system states."""
    OFFLINE = "OFFLINE"
    ONLINE = "ONLINE"
    LISTENING = "LISTENING"
    THINKING = "THINKING"
    SPEAKING = "SPEAKING"
    EXECUTING = "EXECUTING"
    ERROR = "ERROR"


class StateManager:
    """Manages system state and notifies listeners of state changes."""

    def __init__(self):
        self._state = SystemState.OFFLINE
        self._listeners: list[Callable] = []
        self._is_listening = False
        self._is_speaking = False
        self._is_processing = False
        self._current_emotion = "neutral"
        self._current_language = "bn"
        self._is_online = False
        self._command_mode = False
        self._last_state_change = time.time()

    @property
    def state(self) -> SystemState:
        return self._state

    @state.setter
    def state(self, new_state: SystemState):
        if new_state != self._state:
            old_state = self._state
            self._state = new_state
            self._last_state_change = time.time()
            self._update_flags(new_state)
            self._notify_listeners(old_state, new_state)

    def _update_flags(self, state: SystemState):
        """Update convenience flags based on state."""
        self._is_listening = state == SystemState.LISTENING
        self._is_speaking = state == SystemState.SPEAKING
        self._is_processing = state in (SystemState.THINKING, SystemState.EXECUTING)
        self._is_online = state != SystemState.OFFLINE

    def _notify_listeners(self, old_state: SystemState, new_state: SystemState):
        """Notify all registered listeners of state change."""
        for listener in self._listeners:
            try:
                listener(old_state, new_state)
            except Exception as e:
                print(f"[StateManager] Listener error: {e}")

    def add_listener(self, callback: Callable):
        """Register a state change listener."""
        self._listeners.append(callback)

    def remove_listener(self, callback: Callable):
        """Remove a state change listener."""
        if callback in self._listeners:
            self._listeners.remove(callback)

    # ── Properties ────────────────────────────────────────────────────────────
    @property
    def is_listening(self) -> bool:
        return self._is_listening

    @property
    def is_speaking(self) -> bool:
        return self._is_speaking

    @property
    def is_processing(self) -> bool:
        return self._is_processing

    @property
    def is_online(self) -> bool:
        return self._is_online

    @property
    def current_emotion(self) -> str:
        return self._current_emotion

    @current_emotion.setter
    def current_emotion(self, emotion: str):
        self._current_emotion = emotion

    @property
    def current_language(self) -> str:
        return self._current_language

    @current_language.setter
    def current_language(self, lang: str):
        self._current_language = lang

    @property
    def command_mode(self) -> bool:
        return self._command_mode

    @command_mode.setter
    def command_mode(self, mode: bool):
        self._command_mode = mode

    def get_status_dict(self) -> dict:
        """Get full status as a dictionary."""
        return {
            "state": self._state.value,
            "is_listening": self._is_listening,
            "is_speaking": self._is_speaking,
            "is_processing": self._is_processing,
            "is_online": self._is_online,
            "current_emotion": self._current_emotion,
            "current_language": self._current_language,
            "command_mode": self._command_mode,
            "uptime": time.time() - self._last_state_change,
        }
