"""Web search command handler."""

from __future__ import annotations

import logging
import urllib.parse
import webbrowser

from voice_assistant.exceptions import CommandExecutionError
from voice_assistant.nlp.intents import Intent
from voice_assistant.skills.base import CommandHandler, CommandResult

logger = logging.getLogger(__name__)


class SearchHandler(CommandHandler):
    """Open a Google search for the given query."""

    @property
    def intent(self) -> Intent:
        return Intent.SEARCH

    def handle(
        self,
        text: str,
        *,
        normalized: str,
        slots: dict[str, str] | None = None,
    ) -> CommandResult:
        del normalized
        query = (slots or {}).get("query", "").strip()
        if not query:
            return CommandResult("What would you like me to search for?", handled=False)

        url = f"https://www.google.com/search?q={urllib.parse.quote_plus(query)}"
        logger.info("Opening browser search: %s", url)

        try:
            opened = webbrowser.open(url)
        except Exception as exc:
            raise CommandExecutionError(
                f"Browser open failed: {exc}",
                user_message="I couldn't open the browser. Please search manually.",
            ) from exc

        if not opened:
            return CommandResult(
                "I couldn't open the browser. Please search manually.",
                handled=False,
            )

        return CommandResult(f"Searching for {query}")
