"""Application-specific exceptions with user-facing messages."""

from __future__ import annotations


class VoiceAssistantError(Exception):
    """Base exception for recoverable voice assistant failures."""

    def __init__(self, message: str, *, user_message: str | None = None) -> None:
        super().__init__(message)
        self.user_message = user_message or (
            "Something went wrong. Please try again."
        )


class ConfigurationError(VoiceAssistantError):
    """Invalid or missing configuration."""


class SpeechRecognitionError(VoiceAssistantError):
    """Microphone capture or speech-to-text failures."""


class SpeechSynthesisError(VoiceAssistantError):
    """Text-to-speech engine failures."""


class CommandExecutionError(VoiceAssistantError):
    """Skill or command handler failures."""
