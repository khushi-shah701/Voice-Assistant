"""Exit command handler."""

from __future__ import annotations

from voice_assistant.nlp.intents import Intent
from voice_assistant.skills.base import CommandHandler, CommandResult

GOODBYE_MESSAGE = "Goodbye. Have a great day!"


class ExitHandler(CommandHandler):
    """End the assistant session."""

    @property
    def intent(self) -> Intent:
        return Intent.EXIT

    def handle(
        self,
        text: str,
        *,
        normalized: str,
        slots: dict[str, str] | None = None,
    ) -> CommandResult:
        del text, normalized, slots
        return CommandResult(GOODBYE_MESSAGE, exit_session=True)
