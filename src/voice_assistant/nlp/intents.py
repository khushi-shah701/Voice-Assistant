"""Intent labels for spoken user commands."""

from __future__ import annotations

from enum import Enum


class Intent(Enum):
    """Supported voice command intents."""

    GREETING = "greeting"
    TIME = "time"
    DATE = "date"
    SEARCH = "search"
    WEATHER = "weather"
    EMAIL = "email"
    KNOWLEDGE = "knowledge"
    EXIT = "exit"
    UNKNOWN = "unknown"
