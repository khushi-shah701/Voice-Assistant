"""User-facing terminal output with clean, emoji-enhanced formatting."""

from __future__ import annotations

import sys

_stdout_configured = False


def _configure_stdout() -> None:
    """Use UTF-8 on Windows so emoji render correctly in the terminal."""
    global _stdout_configured
    if _stdout_configured:
        return
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError, ValueError):
            pass
    _stdout_configured = True


def _print(message: str) -> None:
    """Write a single line to stdout and flush immediately."""
    _configure_stdout()
    sys.stdout.write(f"{message}\n")
    sys.stdout.flush()


def show_listening() -> None:
    _print("🎙️  Listening...")


def show_user(text: str) -> None:
    _print(f"🗣️  You: {text}")


def show_assistant(text: str) -> None:
    _print(f"🤖  Assistant: {text}")


def show_error(message: str) -> None:
    _print(f"⚠️  {message}")
