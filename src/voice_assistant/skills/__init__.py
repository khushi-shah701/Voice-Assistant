"""Default command handler registry."""

from __future__ import annotations

from voice_assistant.nlp.intents import Intent
from voice_assistant.skills.base import CommandHandler
from voice_assistant.skills.datetime_skill import DateHandler, TimeHandler
from voice_assistant.skills.email import EmailHandler
from voice_assistant.skills.email_flow import EmailFlow
from voice_assistant.skills.exit import ExitHandler
from voice_assistant.skills.greeting import GreetingHandler
from voice_assistant.skills.knowledge import KnowledgeHandler
from voice_assistant.skills.search import SearchHandler
from voice_assistant.skills.weather import WeatherHandler


def get_intent_handlers(email_flow: EmailFlow | None = None) -> dict[Intent, CommandHandler]:
    """Map each intent to its handler implementation."""
    flow = email_flow or EmailFlow()
    return {
        Intent.SEARCH: SearchHandler(),
        Intent.WEATHER: WeatherHandler(),
        Intent.KNOWLEDGE: KnowledgeHandler(),
        Intent.EMAIL: EmailHandler(flow),
        Intent.TIME: TimeHandler(),
        Intent.DATE: DateHandler(),
        Intent.GREETING: GreetingHandler(),
        Intent.EXIT: ExitHandler(),
    }


def get_default_handlers() -> list[CommandHandler]:
    """Return handlers in priority order (most specific first)."""
    return list(get_intent_handlers().values())


__all__ = ["get_default_handlers", "get_intent_handlers"]
