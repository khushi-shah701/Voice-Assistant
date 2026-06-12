"""Configure application logging to write exclusively to a log file."""

from __future__ import annotations

import logging
from pathlib import Path

DEFAULT_LOG_FILE = Path("assistant.log")


def setup_logging(log_file: Path | str = DEFAULT_LOG_FILE) -> Path:
    """Send all log output to *log_file* and keep the terminal clean."""
    path = Path(log_file)
    path.parent.mkdir(parents=True, exist_ok=True)

    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(logging.DEBUG)

    handler = logging.FileHandler(path, encoding="utf-8")
    handler.setLevel(logging.DEBUG)
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        ),
    )
    root.addHandler(handler)

    logging.getLogger(__name__).info("Logging initialized → %s", path.resolve())
    return path
