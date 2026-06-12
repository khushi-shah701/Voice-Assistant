"""Entrypoint for the voice assistant."""

from __future__ import annotations

import logging
from pathlib import Path

from voice_assistant import console
from voice_assistant.assistant import VoiceAssistant
from voice_assistant.logging_setup import setup_logging

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOG_FILE = PROJECT_ROOT / "assistant.log"


def main() -> None:
    try:
        setup_logging(LOG_FILE)
    except OSError as exc:
        console.show_error("Could not write to the log file. Continuing without file logging.")
        logging.basicConfig(level=logging.DEBUG)

    VoiceAssistant().run()


if __name__ == "__main__":
    main()
