"""Send email command handler."""

from __future__ import annotations

from voice_assistant.nlp.intents import Intent
from voice_assistant.skills.base import CommandHandler, CommandResult
from voice_assistant.skills.email_flow import EmailFlow


class EmailHandler(CommandHandler):
    """Start the multi-step email composition flow."""

    def __init__(self, flow: EmailFlow) -> None:
        self._flow = flow

    @property
    def intent(self) -> Intent:
        return Intent.EMAIL

    def handle(
        self,
        text: str,
        *,
        normalized: str,
        slots: dict[str, str] | None = None,
    ) -> CommandResult:
        del text, normalized, slots
        return self._flow.start()
