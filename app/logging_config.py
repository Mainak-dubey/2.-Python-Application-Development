"""Central application logging configuration."""

import logging
import os
from pathlib import Path

from app.config import PROJECT_ROOT


def configure_logging() -> None:
    """Configure console and rotating file logs without duplicating handlers."""
    log_dir = PROJECT_ROOT / "logs"
    log_dir.mkdir(exist_ok=True)
    level = os.getenv("LOG_LEVEL", "INFO").upper()
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    root = logging.getLogger()
    if root.handlers:
        return
    root.setLevel(getattr(logging, level, logging.INFO))
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    root.addHandler(console)
    try:
        from logging.handlers import RotatingFileHandler

        file_handler = RotatingFileHandler(
            Path(log_dir) / "student_api.log", maxBytes=1_000_000, backupCount=3
        )
        file_handler.setFormatter(formatter)
        root.addHandler(file_handler)
    except OSError:
        root.warning("File logging unavailable; continuing with console logging")
