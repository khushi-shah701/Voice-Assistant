"""Wikipedia knowledge query handler."""

from __future__ import annotations

import logging
import re
from urllib.parse import quote

import requests

from voice_assistant.exceptions import CommandExecutionError
from voice_assistant.nlp.intents import Intent
from voice_assistant.settings import WikipediaSettings
from voice_assistant.skills.base import CommandHandler, CommandResult

logger = logging.getLogger(__name__)

_TIMEOUT_SECONDS = 10
_SEARCH_API = "https://{lang}.wikipedia.org/w/api.php"
_SUMMARY_API = "https://{lang}.wikipedia.org/api/rest_v1/page/summary/{title}"


class KnowledgeHandler(CommandHandler):
    """Answer knowledge questions using the Wikipedia API."""

    def __init__(self, settings: WikipediaSettings | None = None) -> None:
        self._settings = settings or WikipediaSettings()

    @property
    def intent(self) -> Intent:
        return Intent.KNOWLEDGE

    def handle(
        self,
        text: str,
        *,
        normalized: str,
        slots: dict[str, str] | None = None,
    ) -> CommandResult:
        del text, normalized
        topic = (slots or {}).get("topic", "").strip()
        if not topic:
            return CommandResult("What would you like to know about?", handled=False)

        try:
            message = self._fetch_answer(topic)
        except CommandExecutionError as exc:
            return CommandResult(exc.user_message, handled=False)

        return CommandResult(message)

    def _fetch_answer(self, topic: str) -> str:
        headers = {"User-Agent": self._settings.user_agent}
        summary = self._try_summary(topic, headers=headers)
        if summary is None:
            title = self._search_title(topic, headers=headers)
            if title is None:
                raise CommandExecutionError(
                    f"No Wikipedia article found for: {topic}",
                    user_message=f"I couldn't find information about {topic}.",
                )
            summary = self._get_summary(title, headers=headers)

        concise = _concise_summary(summary, self._settings.max_chars)
        return concise

    def _try_summary(self, topic: str, *, headers: dict[str, str]) -> str | None:
        try:
            return self._get_summary(topic, headers=headers)
        except CommandExecutionError:
            return None

    def _get_summary(self, title: str, *, headers: dict[str, str]) -> str:
        lang = self._settings.language
        encoded_title = quote(title.replace(" ", "_"), safe="")
        url = _SUMMARY_API.format(lang=lang, title=encoded_title)

        try:
            response = requests.get(url, headers=headers, timeout=_TIMEOUT_SECONDS)
        except requests.RequestException as exc:
            logger.error("Wikipedia summary request failed: %s", exc)
            raise CommandExecutionError(
                f"Wikipedia request failed: {exc}",
                user_message=(
                    "I couldn't reach Wikipedia. Please check your internet connection."
                ),
            ) from exc

        if response.status_code == 404:
            raise CommandExecutionError(
                f"Wikipedia page not found: {title}",
                user_message=f"I couldn't find a Wikipedia article for {title}.",
            )
        if not response.ok:
            raise CommandExecutionError(
                f"Wikipedia API error {response.status_code}",
                user_message="I couldn't get that information right now.",
            )

        payload = response.json()
        extract = payload.get("extract", "").strip()
        if not extract:
            raise CommandExecutionError(
                f"Empty Wikipedia summary for: {title}",
                user_message=f"I found {title}, but there was no summary available.",
            )

        logger.info("Wikipedia summary fetched for %r", payload.get("title", title))
        return extract

    def _search_title(self, query: str, *, headers: dict[str, str]) -> str | None:
        lang = self._settings.language
        url = _SEARCH_API.format(lang=lang)
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "srlimit": 1,
        }

        try:
            response = requests.get(
                url,
                params=params,
                headers=headers,
                timeout=_TIMEOUT_SECONDS,
            )
        except requests.RequestException as exc:
            logger.error("Wikipedia search request failed: %s", exc)
            raise CommandExecutionError(
                f"Wikipedia search failed: {exc}",
                user_message=(
                    "I couldn't reach Wikipedia. Please check your internet connection."
                ),
            ) from exc

        if not response.ok:
            raise CommandExecutionError(
                f"Wikipedia search error {response.status_code}",
                user_message="I couldn't search Wikipedia right now.",
            )

        results = response.json().get("query", {}).get("search", [])
        if not results:
            return None
        return results[0]["title"]


def _concise_summary(text: str, max_chars: int) -> str:
    """Trim a Wikipedia extract to a short spoken answer."""
    cleaned = re.sub(r"\s+", " ", text.strip())
    if len(cleaned) <= max_chars:
        return cleaned

    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    summary = ""
    for sentence in sentences:
        candidate = f"{summary} {sentence}".strip()
        if len(candidate) > max_chars and summary:
            break
        summary = candidate

    if summary:
        return summary

    truncated = cleaned[:max_chars].rsplit(" ", 1)[0]
    return f"{truncated}..."
