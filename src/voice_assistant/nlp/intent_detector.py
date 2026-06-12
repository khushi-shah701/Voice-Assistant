"""Natural-language intent detection for spoken commands."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field

from voice_assistant.nlp.intents import Intent

logger = logging.getLogger(__name__)

_SEARCH = re.compile(
    r"^(?:please\s+)?(?:can you\s+)?"
    r"(?:search(?:\s+for)?|google|look up|find)\s+(.+)$",
    re.IGNORECASE,
)

_TIME = (
    re.compile(r"what(?:'s| is) the time(?:\s+now)?"),
    re.compile(r"what time is it(?:\s+now)?"),
    re.compile(r"tell me (?:the |what )?time(?:\s+is it)?"),
    re.compile(r"(?:the )?current time"),
    re.compile(r"do you know (?:the )?time"),
    re.compile(r"time please"),
)

_DATE = (
    re.compile(r"what(?:'s| is) (?:the |today'?s )?date"),
    re.compile(r"tell me (?:the |today'?s )?date"),
    re.compile(r"what day is it(?: today)?"),
    re.compile(r"(?:the )?current date"),
    re.compile(r"today'?s date"),
)

_WEATHER_CITY = re.compile(
    r"(?:what(?:'s| is)|how'?s|tell me) (?:the )?weather (?:in|for|at) (.+)$",
    re.IGNORECASE,
)
_WEATHER = (
    re.compile(r"(?:what(?:'s| is)|how'?s|tell me) (?:the )?weather"),
    re.compile(r"(?:current|today'?s) weather"),
    re.compile(r"^weather(?: please)?$"),
    re.compile(r"^how'?s the weather(?: today)?$"),
)

_EMAIL = (
    re.compile(r"^send (?:an )?email$"),
    re.compile(r"^(?:compose|write) (?:an )?email$"),
    re.compile(r"^email someone$"),
    re.compile(r"^i want to send (?:an )?email$"),
)

_KNOWLEDGE = re.compile(
    r"^(?:who (?:is|was)|what (?:is|are)|tell me about|explain|"
    r"(?:wiki(?:pedia)?))\s+(.+)$",
    re.IGNORECASE,
)

_GREETING = (
    re.compile(r"\b(?:hello|hi|hey|howdy)\b"),
    re.compile(r"good (?:morning|afternoon|evening)"),
    re.compile(r"what'?s up"),
)

_EXIT = (
    re.compile(r"^(?:please\s+)?(?:exit|quit|stop|bye|goodbye)[.!]?$"),
    re.compile(r"^good\s*bye[.!]?$"),
)


@dataclass(frozen=True)
class IntentMatch:
    """Detected intent with optional extracted slots."""

    intent: Intent
    slots: dict[str, str] = field(default_factory=dict)


class IntentDetector:
    """Map free-form speech to a structured intent."""

    def detect(self, text: str) -> IntentMatch:
        """Return the best matching intent for *text*."""
        normalized = _normalize(text)
        if not normalized:
            return IntentMatch(Intent.UNKNOWN)

        search = _SEARCH.match(normalized)
        if search is not None:
            query = search.group(1).strip()
            logger.debug("Detected SEARCH intent with query=%r", query)
            return IntentMatch(Intent.SEARCH, slots={"query": query})

        if _matches_any(normalized, _TIME):
            logger.debug("Detected TIME intent")
            return IntentMatch(Intent.TIME)

        if _matches_any(normalized, _DATE):
            logger.debug("Detected DATE intent")
            return IntentMatch(Intent.DATE)

        weather_city = _WEATHER_CITY.match(normalized)
        if weather_city is not None:
            city = weather_city.group(1).strip()
            logger.debug("Detected WEATHER intent with city=%r", city)
            return IntentMatch(Intent.WEATHER, slots={"city": city})

        if _matches_any(normalized, _WEATHER):
            logger.debug("Detected WEATHER intent")
            return IntentMatch(Intent.WEATHER)

        if _matches_any(normalized, _EMAIL):
            logger.debug("Detected EMAIL intent")
            return IntentMatch(Intent.EMAIL)

        knowledge = _KNOWLEDGE.match(normalized)
        if knowledge is not None:
            topic = knowledge.group(1).strip()
            logger.debug("Detected KNOWLEDGE intent with topic=%r", topic)
            return IntentMatch(Intent.KNOWLEDGE, slots={"topic": topic})

        if _matches_any(normalized, _EXIT):
            logger.debug("Detected EXIT intent")
            return IntentMatch(Intent.EXIT)

        if _matches_any(normalized, _GREETING):
            logger.debug("Detected GREETING intent")
            return IntentMatch(Intent.GREETING)

        logger.debug("No intent matched for %r", text)
        return IntentMatch(Intent.UNKNOWN)


def _normalize(text: str) -> str:
    cleaned = text.strip().lower()
    return cleaned.replace("’", "'").replace("`", "'")


def _matches_any(text: str, patterns: tuple[re.Pattern[str], ...]) -> bool:
    return any(pattern.search(text) for pattern in patterns)
