"""Greeting command handler."""

from __future__ import annotations

from voice_assistant.nlp.intents import Intent
from voice_assistant.skills.base import CommandHandler, CommandResult


class GreetingHandler(CommandHandler):
    """Respond to greeting intents."""

    @property
    def intent(self) -> Intent:
        return Intent.GREETING

    def handle(
        self,
        text: str,
        *,
        normalized: str,
        slots: dict[str, str] | None = None,
    ) -> CommandResult:
        del text, normalized, slots
        return CommandResult("Hello, how can I help you today?")
