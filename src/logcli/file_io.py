"""File operations for LogCLI."""
import json
from datetime import datetime
from pathlib import Path

from logcli.decorators import log_calls

from .exceptions import LogReadError, LogWriteError


@log_calls
def read_log_file(path: str | Path) -> str:
    """Read log file contents as UTF-8 text."""
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise LogReadError(
            f"Unable to read log file '{path}': {exc}"
        ) from exc

def json_default(value: object) -> str:
    if isinstance(value, datetime):
        return value.isoformat(sep=" ")

    raise TypeError(
        f"Object of type {type(value).__name__} is not JSON serializable"
    )


def write_json(path: str | Path, data: object) -> None:
    """Write data to a JSON file."""
    text = json.dumps(
        data,
        indent=2,
        ensure_ascii=False,
        default=json_default,
    )

    try:
        Path(path).write_text(text, encoding="utf-8")
    except (OSError, UnicodeEncodeError) as exc:
        raise LogWriteError(
            f"Unable to write JSON file '{path}': {exc}"
        ) from exc