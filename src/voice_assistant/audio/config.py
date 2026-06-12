"""Audio configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv

from voice_assistant.exceptions import ConfigurationError

load_dotenv()

_ALLOWED_STT = frozenset({"google", "vosk"})
_ALLOWED_TTS = frozenset({"edge_tts"})


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


def _env_choice(name: str, default: str, allowed: frozenset[str]) -> str:
    value = _env(name, default).strip().lower()
    if value not in allowed:
        raise ConfigurationError(
            f"Invalid value for {name!r}: {value!r}. "
            f"Allowed values: {', '.join(sorted(allowed))}.",
            user_message="Configuration error. Please check your settings.",
        )
    return value


def _env_int(name: str, default: int, *, minimum: int | None = None) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        raise ConfigurationError(
            f"Invalid integer for {name!r}: {raw!r}.",
            user_message="Configuration error. Please check your settings.",
        ) from exc
    if minimum is not None and value < minimum:
        raise ConfigurationError(
            f"{name} must be >= {minimum}, got {value}.",
            user_message="Configuration error. Please check your settings.",
        )
    return value


def _env_float(
    name: str,
    default: float | None,
    *,
    minimum: float | None = None,
    maximum: float | None = None,
) -> float | None:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        value = float(raw)
    except ValueError as exc:
        raise ConfigurationError(
            f"Invalid number for {name!r}: {raw!r}.",
            user_message="Configuration error. Please check your settings.",
        ) from exc
    if minimum is not None and value < minimum:
        raise ConfigurationError(
            f"{name} must be >= {minimum}, got {value}.",
            user_message="Configuration error. Please check your settings.",
        )
    if maximum is not None and value > maximum:
        raise ConfigurationError(
            f"{name} must be <= {maximum}, got {value}.",
            user_message="Configuration error. Please check your settings.",
        )
    return value


@dataclass(frozen=True)
class AudioSettings:
    """Settings for speech recognition and text-to-speech providers."""

    stt_provider: Literal["google", "vosk"] = field(
        default_factory=lambda: _env_choice(  # type: ignore[arg-type]
            "VOICE_STT_PROVIDER",
            "google",
            _ALLOWED_STT,
        ),
    )
    tts_provider: Literal["edge_tts"] = field(
        default_factory=lambda: _env_choice(  # type: ignore[arg-type]
            "VOICE_TTS_PROVIDER",
            "edge_tts",
            _ALLOWED_TTS,
        ),
    )
    tts_voice: str = field(
        default_factory=lambda: _env("VOICE_TTS_VOICE", "en-US-AriaNeural"),
    )
    vosk_model_path: Path = field(
        default_factory=lambda: Path(
            _env("VOICE_VOSK_MODEL_PATH", "data/models/vosk-model-small-en-us-0.15"),
        ),
    )
    sample_rate: int = field(
        default_factory=lambda: _env_int("VOICE_SAMPLE_RATE", 16_000, minimum=1),
    )
    listen_timeout: float | None = field(
        default_factory=lambda: _env_float("VOICE_LISTEN_TIMEOUT", 5.0, minimum=0),
    )
    phrase_time_limit: float | None = field(
        default_factory=lambda: _env_float(
            "VOICE_PHRASE_TIME_LIMIT",
            10.0,
            minimum=0,
        ),
    )
    tts_rate: int = field(
        default_factory=lambda: _env_int("VOICE_TTS_RATE", 175, minimum=1),
    )
    tts_volume: float = field(
        default_factory=lambda: _env_float(  # type: ignore[arg-type]
            "VOICE_TTS_VOLUME",
            1.0,
            minimum=0.0,
            maximum=1.0,
        ),
    )
