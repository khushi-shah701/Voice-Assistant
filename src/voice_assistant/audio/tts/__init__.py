"""Text-to-speech provider implementations."""

from typing import TYPE_CHECKING

__all__ = ["EdgeTtsEngine"]


def __getattr__(name: str):
    if name == "EdgeTtsEngine":
        from voice_assistant.audio.tts.edge_tts_engine import EdgeTtsEngine

        return EdgeTtsEngine
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


if TYPE_CHECKING:
    from voice_assistant.audio.tts.edge_tts_engine import EdgeTtsEngine
