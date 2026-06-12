"""Command routing and processing."""

from __future__ import annotations

import logging
import re

from voice_assistant.exceptions import CommandExecutionError
from voice_assistant.nlp.intent_detector import IntentDetector
from voice_assistant.nlp.intents import Intent
from voice_assistant.skills import get_intent_handlers
from voice_assistant.skills.base import CommandHandler, CommandResult
from voice_assistant.skills.email_flow import EmailFlow

logger = logging.getLogger(__name__)

_HANDLER_FAILURE_MESSAGE = (
    "Sorry, I couldn't complete that request. Please try again."
)
_CANCEL = re.compile(r"^cancel$", re.IGNORECASE)


class CommandProcessor:
    """Detect intent and route speech to the matching command handler."""

    def __init__(
        self,
        handlers: dict[Intent, CommandHandler] | None = None,
        detector: IntentDetector | None = None,
        email_flow: EmailFlow | None = None,
    ) -> None:
        self._email_flow = email_flow or EmailFlow()
        self._handlers = dict(handlers or get_intent_handlers(self._email_flow))
        self._detector = detector or IntentDetector()

    def process(self, text: str) -> CommandResult:
        """Run *text* through intent detection and return a spoken response."""
        cleaned = text.strip()
        if not cleaned:
            return CommandResult(
                "Sorry, I didn't catch that. Please try again.",
                handled=False,
            )

        normalized = cleaned.lower()

        if self._email_flow.active:
            if _CANCEL.match(normalized):
                logger.info("Email flow cancelled by user")
                return self._email_flow.cancel()
            logger.info("Advancing email flow with input: %r", cleaned)
            return self._email_flow.advance(cleaned)

        logger.info("Processing command: %r", cleaned)

        match = self._detector.detect(cleaned)
        logger.info("Detected intent: %s", match.intent.value)

        if match.intent is Intent.UNKNOWN:
            logger.info("No intent matched; using fallback response.")
            return CommandResult(
                f'I heard you say "{cleaned}". How can I assist you further?',
                handled=False,
            )

        handler = self._handlers.get(match.intent)
        if handler is None:
            logger.warning("No handler registered for intent %s", match.intent.value)
            return CommandResult(_HANDLER_FAILURE_MESSAGE, handled=False)

        try:
            result = handler.handle(
                cleaned,
                normalized=normalized,
                slots=match.slots,
            )
        except CommandExecutionError as exc:
            logger.error("Handler %s failed: %s", handler.__class__.__name__, exc)
            return CommandResult(exc.user_message, handled=False)
        except Exception:
            logger.exception(
                "Unexpected failure in %s",
                handler.__class__.__name__,
            )
            return CommandResult(_HANDLER_FAILURE_MESSAGE, handled=False)

        logger.info(
            "Handled by %s → %r",
            handler.__class__.__name__,
            result.response,
        )
        return result
