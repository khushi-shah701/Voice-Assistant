"""Microsoft Edge text-to-speech backend via edge-tts."""

from __future__ import annotations

import asyncio
import logging
import os
import tempfile
from pathlib import Path

import edge_tts
import pygame

from voice_assistant.audio.base import TextToSpeech
from voice_assistant.exceptions import SpeechSynthesisError

logger = logging.getLogger(__name__)

_DEFAULT_VOICE = "en-US-AriaNeural"
_BASELINE_RATE = 175


def _rate_to_edge(rate: int) -> str:
    """Map the legacy WPM-style rate setting to an edge-tts rate string."""
    offset = int((rate - _BASELINE_RATE) / _BASELINE_RATE * 100)
    offset = max(-50, min(100, offset))
    return f"{offset:+d}%"


class EdgeTtsEngine(TextToSpeech):
    """Speak text using edge-tts synthesis and local audio playback."""

    def __init__(
        self,
        *,
        voice: str = _DEFAULT_VOICE,
        rate: int = _BASELINE_RATE,
        volume: float = 1.0,
    ) -> None:
        try:
            pygame.mixer.init()
        except pygame.error as exc:
            raise SpeechSynthesisError(
                f"Audio playback initialization failed: {exc}",
                user_message="Text-to-speech is unavailable right now.",
            ) from exc

        self._voice = voice
        self._rate = _rate_to_edge(rate)
        self._volume = max(0.0, min(volume, 1.0))
        self._stopped = False

    def speak(self, text: str, *, block: bool = True) -> None:
        cleaned = text.strip()
        if not cleaned:
            return

        self._stopped = False
        audio_path = self._synthesize(cleaned)

        try:
            pygame.mixer.music.load(audio_path)
            pygame.mixer.music.set_volume(self._volume)
            pygame.mixer.music.play()
            logger.info("Speaking: %s", cleaned)

            if block:
                self._wait_for_playback()
        except pygame.error as exc:
            raise SpeechSynthesisError(
                f"edge-tts playback failed: {exc}",
                user_message="I couldn't speak the response. Please try again.",
            ) from exc
        finally:
            _safe_unlink(audio_path)

    def stop(self) -> None:
        self._stopped = True
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()

    def close(self) -> None:
        self.stop()
        if pygame.mixer.get_init():
            pygame.mixer.quit()

    def _wait_for_playback(self) -> None:
        clock = pygame.time.Clock()
        while pygame.mixer.music.get_busy():
            if self._stopped:
                pygame.mixer.music.stop()
                return
            clock.tick(10)

    def _synthesize(self, text: str) -> str:
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as handle:
            audio_path = handle.name

        try:
            asyncio.run(self._save_audio(text, audio_path))
        except Exception as exc:
            _safe_unlink(audio_path)
            raise SpeechSynthesisError(
                f"edge-tts synthesis failed: {exc}",
                user_message=(
                    "Text-to-speech is unavailable right now. "
                    "Please check your internet connection."
                ),
            ) from exc

        return audio_path

    async def _save_audio(self, text: str, audio_path: str) -> None:
        communicate = edge_tts.Communicate(text, self._voice, rate=self._rate)
        await communicate.save(audio_path)


def _safe_unlink(path: str | Path) -> None:
    try:
        os.unlink(path)
    except OSError:
        logger.debug("Temporary audio file already removed: %s", path)
