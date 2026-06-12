"""Application settings loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


@dataclass(frozen=True)
class WeatherSettings:
    """OpenWeatherMap configuration."""

    api_key: str = field(default_factory=lambda: _env("OPENWEATHERMAP_API_KEY"))
    default_city: str = field(default_factory=lambda: _env("VOICE_WEATHER_CITY", "London"))
    units: str = field(default_factory=lambda: _env("VOICE_WEATHER_UNITS", "metric"))


def _env_int(name: str, default: int) -> int:
    raw = _env(name, str(default))
    try:
        return int(raw)
    except ValueError:
        return default


def _env_bool(name: str, default: bool) -> bool:
    raw = _env(name, "true" if default else "false").lower()
    return raw in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class EmailSettings:
    """SMTP configuration for sending email."""

    smtp_host: str = field(default_factory=lambda: _env("SMTP_HOST", "smtp.gmail.com"))
    smtp_port: int = field(default_factory=lambda: _env_int("SMTP_PORT", 587))
    smtp_user: str = field(default_factory=lambda: _env("SMTP_USER"))
    smtp_password: str = field(default_factory=lambda: _env("SMTP_PASSWORD"))
    smtp_from: str = field(default_factory=lambda: _env("SMTP_FROM"))
    use_tls: bool = field(default_factory=lambda: _env_bool("SMTP_USE_TLS", True))

    @property
    def sender(self) -> str:
        return self.smtp_from or self.smtp_user

    @property
    def configured(self) -> bool:
        return bool(self.smtp_host and self.sender and self.smtp_password)


@dataclass(frozen=True)
class WikipediaSettings:
    """Wikipedia API configuration."""

    language: str = field(default_factory=lambda: _env("VOICE_WIKIPEDIA_LANG", "en"))
    max_chars: int = field(default_factory=lambda: _env_int("VOICE_WIKIPEDIA_MAX_CHARS", 280))
    user_agent: str = field(
        default_factory=lambda: _env("VOICE_WIKIPEDIA_USER_AGENT", "VoiceAssistant/1.0"),
    )
