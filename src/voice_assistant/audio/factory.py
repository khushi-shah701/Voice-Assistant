"""Factory helpers for creating audio providers from settings."""

from __future__ import annotations

from voice_assistant.audio.base import SpeechRecognizer, TextToSpeech
from voice_assistant.audio.config import AudioSettings
from voice_assistant.exceptions import ConfigurationError, SpeechSynthesisError


def create_recognizer(settings: AudioSettings | None = None) -> SpeechRecognizer:
    """Build a speech recognizer based on configured provider."""
    cfg = settings or AudioSettings()

    try:
        if cfg.stt_provider == "google":
            from voice_assistant.audio.stt.google import GoogleSpeechRecognizer

            return GoogleSpeechRecognizer()

        if cfg.stt_provider == "vosk":
            from voice_assistant.audio.stt.vosk import VoskSpeechRecognizer

            return VoskSpeechRecognizer(
                cfg.vosk_model_path,
                sample_rate=cfg.sample_rate,
            )
    except FileNotFoundError as exc:
        raise ConfigurationError(
            str(exc),
            user_message=(
                "Speech model not found. Please download the Vosk model "
                "or switch to Google speech recognition."
            ),
        ) from exc

    raise ConfigurationError(
        f"Unsupported STT provider: {cfg.stt_provider!r}",
        user_message="Unsupported speech recognition provider.",
    )


def create_tts(settings: AudioSettings | None = None) -> TextToSpeech:
    """Build a text-to-speech engine based on configured provider."""
    cfg = settings or AudioSettings()

    try:
        if cfg.tts_provider == "edge_tts":
            from voice_assistant.audio.tts.edge_tts_engine import EdgeTtsEngine

            return EdgeTtsEngine(
                voice=cfg.tts_voice,
                rate=cfg.tts_rate,
                volume=cfg.tts_volume,
            )
    except SpeechSynthesisError:
        raise
    except Exception as exc:
        raise SpeechSynthesisError(
            f"Failed to initialize TTS provider {cfg.tts_provider!r}: {exc}",
            user_message="Text-to-speech is unavailable right now.",
        ) from exc

    raise ConfigurationError(
        f"Unsupported TTS provider: {cfg.tts_provider!r}",
        user_message="Unsupported text-to-speech provider.",
    )
