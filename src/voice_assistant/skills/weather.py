"""Weather command handler using OpenWeatherMap."""

from __future__ import annotations

import logging

import requests

from voice_assistant.exceptions import CommandExecutionError
from voice_assistant.nlp.intents import Intent
from voice_assistant.settings import WeatherSettings
from voice_assistant.skills.base import CommandHandler, CommandResult

logger = logging.getLogger(__name__)

_API_URL = "https://api.openweathermap.org/data/2.5/weather"
_TIMEOUT_SECONDS = 10


class WeatherHandler(CommandHandler):
    """Fetch and speak current weather for a city."""

    def __init__(self, settings: WeatherSettings | None = None) -> None:
        self._settings = settings or WeatherSettings()

    @property
    def intent(self) -> Intent:
        return Intent.WEATHER

    def handle(
        self,
        text: str,
        *,
        normalized: str,
        slots: dict[str, str] | None = None,
    ) -> CommandResult:
        del text, normalized

        if not self._settings.api_key:
            return CommandResult(
                "Weather is not configured. Please add your OpenWeatherMap API key.",
                handled=False,
            )

        city = (slots or {}).get("city", "").strip() or self._settings.default_city
        try:
            message = self._fetch_weather(city)
        except CommandExecutionError as exc:
            return CommandResult(exc.user_message, handled=False)

        return CommandResult(message)

    def _fetch_weather(self, city: str) -> str:
        params = {
            "q": city,
            "appid": self._settings.api_key,
            "units": self._settings.units,
        }

        try:
            response = requests.get(
                _API_URL,
                params=params,
                timeout=_TIMEOUT_SECONDS,
            )
        except requests.RequestException as exc:
            logger.error("Weather API request failed: %s", exc)
            raise CommandExecutionError(
                f"Weather request failed: {exc}",
                user_message=(
                    "I couldn't reach the weather service. "
                    "Please check your internet connection."
                ),
            ) from exc

        if response.status_code == 401:
            raise CommandExecutionError(
                "Invalid OpenWeatherMap API key.",
                user_message="Weather service authentication failed. Please check your API key.",
            )
        if response.status_code == 404:
            raise CommandExecutionError(
                f"City not found: {city}",
                user_message=f"I couldn't find weather information for {city}.",
            )
        if not response.ok:
            raise CommandExecutionError(
                f"Weather API error {response.status_code}: {response.text}",
                user_message="I couldn't get the weather right now. Please try again later.",
            )

        payload = response.json()
        location = payload.get("name", city)
        temperature = payload["main"]["temp"]
        description = payload["weather"][0]["description"]

        temp_spoken = _format_temperature(temperature, self._settings.units)
        return (
            f"The weather in {location} is {temp_spoken} "
            f"with {description}."
        )


def _format_temperature(value: float, units: str) -> str:
    rounded = round(value)
    if units == "imperial":
        return f"{rounded} degrees Fahrenheit"
    return f"{rounded} degrees Celsius"
