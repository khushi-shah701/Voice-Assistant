"""Date and time command handlers."""

from __future__ import annotations

from datetime import datetime

from voice_assistant.nlp.intents import Intent
from voice_assistant.skills.base import CommandHandler, CommandResult


class TimeHandler(CommandHandler):
    """Speak the current system time."""

    @property
    def intent(self) -> Intent:
        return Intent.TIME

    def handle(
        self,
        text: str,
        *,
        normalized: str,
        slots: dict[str, str] | None = None,
    ) -> CommandResult:
        del text, normalized, slots
        now = datetime.now()
        spoken = now.strftime("%I:%M %p").lstrip("0")
        return CommandResult(f"The current time is {spoken}")


class DateHandler(CommandHandler):
    """Speak today's system date."""

    @property
    def intent(self) -> Intent:
        return Intent.DATE

    def handle(
        self,
        text: str,
        *,
        normalized: str,
        slots: dict[str, str] | None = None,
    ) -> CommandResult:
        del text, normalized, slots
        today = datetime.now().strftime("%A, %B %d, %Y")
        return CommandResult(f"Today's date is {today}")
