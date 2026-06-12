"""Shared types for pluggable voice commands."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from voice_assistant.nlp.intents import Intent


@dataclass(frozen=True)
class CommandResult:
    """Outcome of processing a user command."""

    response: str
    handled: bool = True
    exit_session: bool = False


class CommandHandler(ABC):
    """A single voice command the assistant can act on."""

    @property
    @abstractmethod
    def intent(self) -> Intent:
        """Intent this handler is responsible for."""

    @abstractmethod
    def handle(
        self,
        text: str,
        *,
        normalized: str,
        slots: dict[str, str] | None = None,
    ) -> CommandResult:
        """Execute the command and return a spoken response."""
