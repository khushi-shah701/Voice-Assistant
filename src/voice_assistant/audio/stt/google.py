"""Google Speech Recognition backend (online, via SpeechRecognition)."""

from __future__ import annotations

import logging

import speech_recognition as sr

from voice_assistant.audio.base import RecognitionResult, SpeechRecognizer
from voice_assistant.exceptions import SpeechRecognitionError

logger = logging.getLogger(__name__)


class GoogleSpeechRecognizer(SpeechRecognizer):
    """Transcribe speech using Google's web API through the SpeechRecognition library."""

    def __init__(
        self,
        *,
        energy_threshold: int = 300,
        dynamic_energy_threshold: bool = True,
        pause_threshold: float = 0.8,
    ) -> None:
        try:
            self._recognizer = sr.Recognizer()
            self._recognizer.energy_threshold = energy_threshold
            self._recognizer.dynamic_energy_threshold = dynamic_energy_threshold
            self._recognizer.pause_threshold = pause_threshold
            self._microphone = sr.Microphone()
        except OSError as exc:
            raise SpeechRecognitionError(
                f"Microphone initialization failed: {exc}",
                user_message="Microphone not available. Please check your audio device.",
            ) from exc

    def listen(
        self,
        timeout: float | None = None,
        phrase_time_limit: float | None = None,
    ) -> RecognitionResult | None:
        try:
            with self._microphone as source:
                logger.info("Adjusting for ambient noise...")
                self._recognizer.adjust_for_ambient_noise(source, duration=0.5)
                logger.info("Listening...")
                audio = self._recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit,
                )
        except sr.WaitTimeoutError:
            logger.debug("Listen timed out with no speech detected.")
            return None
        except OSError as exc:
            raise SpeechRecognitionError(
                f"Microphone capture failed: {exc}",
                user_message="Microphone not available. Please check your audio device.",
            ) from exc

        try:
            text = self._recognizer.recognize_google(audio)
        except sr.UnknownValueError:
            logger.debug("Speech was unintelligible.")
            return None
        except sr.RequestError as exc:
            raise SpeechRecognitionError(
                f"Google speech recognition request failed: {exc}",
                user_message=(
                    "Speech recognition is unavailable right now. "
                    "Please check your internet connection."
                ),
            ) from exc

        cleaned = text.strip()
        if not cleaned:
            return None
        return RecognitionResult(text=cleaned)

    def close(self) -> None:
        return None
