"""Vosk offline speech recognition backend."""

from __future__ import annotations

import json
import logging
import queue
import time
from pathlib import Path

import sounddevice as sd
from vosk import KaldiRecognizer, Model, SetLogLevel

from voice_assistant.audio.base import RecognitionResult, SpeechRecognizer
from voice_assistant.exceptions import ConfigurationError, SpeechRecognitionError

logger = logging.getLogger(__name__)
SetLogLevel(-1)

_DEFAULT_LISTEN_TIMEOUT = 30.0


class VoskSpeechRecognizer(SpeechRecognizer):
    """Transcribe speech locally using a Vosk model and sounddevice capture."""

    def __init__(
        self,
        model_path: Path | str,
        *,
        sample_rate: int = 16_000,
        block_size: int = 8_000,
    ) -> None:
        path = Path(model_path)
        if not path.is_dir():
            raise ConfigurationError(
                f"Vosk model not found at '{path}'.",
                user_message=(
                    "Speech model not found. Please download the Vosk model "
                    "or switch to Google speech recognition."
                ),
            )

        self._sample_rate = sample_rate
        self._block_size = block_size
        try:
            self._model = Model(str(path))
        except Exception as exc:
            raise ConfigurationError(
                f"Failed to load Vosk model from '{path}': {exc}",
                user_message="Speech model could not be loaded.",
            ) from exc
        self._audio_queue: queue.Queue[bytes] = queue.Queue()

    def _callback(self, indata: bytes, frames: int, time_info, status) -> None:
        if status:
            logger.warning("Audio input status: %s", status)
        self._audio_queue.put(bytes(indata))

    def listen(
        self,
        timeout: float | None = None,
        phrase_time_limit: float | None = None,
    ) -> RecognitionResult | None:
        del phrase_time_limit  # Vosk streams until a final utterance is detected.

        effective_timeout = timeout if timeout is not None else _DEFAULT_LISTEN_TIMEOUT
        recognizer = KaldiRecognizer(self._model, self._sample_rate)
        recognizer.SetWords(True)

        while not self._audio_queue.empty():
            self._audio_queue.get_nowait()

        logger.info("Listening (Vosk)...")

        try:
            with sd.RawInputStream(
                samplerate=self._sample_rate,
                blocksize=self._block_size,
                dtype="int16",
                channels=1,
                callback=self._callback,
            ):
                deadline = time.monotonic() + effective_timeout
                while time.monotonic() < deadline:
                    remaining = deadline - time.monotonic()
                    result = self._poll(
                        recognizer,
                        timeout=min(0.25, max(remaining, 0)),
                    )
                    if result is not None:
                        return result
                return None
        except sd.PortAudioError as exc:
            raise SpeechRecognitionError(
                f"Audio device error: {exc}",
                user_message="Microphone not available. Please check your audio device.",
            ) from exc
        except OSError as exc:
            raise SpeechRecognitionError(
                f"Microphone capture failed: {exc}",
                user_message="Microphone not available. Please check your audio device.",
            ) from exc

    def _poll(
        self,
        recognizer: KaldiRecognizer,
        *,
        timeout: float,
    ) -> RecognitionResult | None:
        try:
            data = self._audio_queue.get(timeout=timeout)
        except queue.Empty:
            return None

        if recognizer.AcceptWaveform(data):
            try:
                payload = json.loads(recognizer.Result())
            except json.JSONDecodeError:
                logger.warning("Vosk returned invalid JSON payload.")
                return None
            text = payload.get("text", "").strip()
            if text:
                return RecognitionResult(text=text)
        return None

    def close(self) -> None:
        return None
