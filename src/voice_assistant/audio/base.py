"""Abstract interfaces for speech recognition and text-to-speech."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class RecognitionResult:
    """Transcription returned by a speech recognizer."""

    text: str
    confidence: float | None = None


class SpeechRecognizer(ABC):
    """Listen to microphone input and return transcribed text."""

    @abstractmethod
    def listen(
        self,
        timeout: float | None = None,
        phrase_time_limit: float | None = None,
    ) -> RecognitionResult | None:
        """Capture speech and return a transcription, or None if nothing was heard."""

    def close(self) -> None:
        """Release any resources held by the recognizer."""


class TextToSpeech(ABC):
    """Convert text into spoken audio output."""

    @abstractmethod
    def speak(self, text: str, *, block: bool = True) -> None:
        """Speak the given text."""

    @abstractmethod
    def stop(self) -> None:
        """Stop any in-progress speech."""

    def close(self) -> None:
        """Release any resources held by the TTS engine."""
