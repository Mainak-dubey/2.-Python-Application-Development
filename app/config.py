"""Load simple KEY=value settings from the local .env file when present."""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"


def load_environment_file() -> None:
    """Load project .env values, preserving explicitly exported settings.

    Environment variables provided by the process take precedence. This is the
    usual deployment behavior; restart the app after changing either source.
    """
    if not ENV_FILE.is_file():
        return

    for raw_line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", maxsplit=1)
        name, value = name.strip(), value.strip()
        if value[:1] in {"'", '"'} and value[-1:] == value[:1]:
            value = value[1:-1]
        if name:
            os.environ.setdefault(name, value)


load_environment_file()
