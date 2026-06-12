"""Speech-to-text provider implementations."""

from typing import TYPE_CHECKING

__all__ = ["GoogleSpeechRecognizer", "VoskSpeechRecognizer"]


def __getattr__(name: str):
    if name == "GoogleSpeechRecognizer":
        from voice_assistant.audio.stt.google import GoogleSpeechRecognizer

        return GoogleSpeechRecognizer
    if name == "VoskSpeechRecognizer":
        from voice_assistant.audio.stt.vosk import VoskSpeechRecognizer

        return VoskSpeechRecognizer
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


if TYPE_CHECKING:
    from voice_assistant.audio.stt.google import GoogleSpeechRecognizer
    from voice_assistant.audio.stt.vosk import VoskSpeechRecognizer
