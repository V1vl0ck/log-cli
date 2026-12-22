"""File operations for LogCLI."""

from pathlib import Path

from .exceptions import LogReadError


def read_log_file(path: str | Path) -> str:
    """Read log file contents as UTF-8 text."""
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise LogReadError(
            f"Unable to read log file '{path}': {exc}"
        ) from exc