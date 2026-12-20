"""Parsing and validation of web server logs."""

import re
from datetime import datetime

from .exceptions import UnsupportedFormatError
from .models import LogRecord

LOG_PATTERN = re.compile(
    r"\[(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\] "
    r"\[(?P<level>DEBUG|INFO|WARNING|ERROR|CRITICAL)\] "
    r"(?P<path>/\S*) "
    r"(?P<code>\d{3}) "
    r"(?P<duration_ms>\d+)ms"
)

TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"


def parse_log(line: str) -> LogRecord:
    """Parse and validate a single log entry."""
    match = LOG_PATTERN.fullmatch(line.strip())

    if match is None:
        raise UnsupportedFormatError(f"Invalid log format: {line}")
    
    code = int(match.group("code"))
    if not 100 <= code <= 599:
        raise UnsupportedFormatError(f"Invalid status code: {code}")
    
    try:
        timestamp = datetime.strptime(
        match.group("timestamp"), TIMESTAMP_FORMAT
    )
    except ValueError as exc:
        raise UnsupportedFormatError("Invalid timestamp") from exc

    return {
        "timestamp": timestamp,
        "level": match.group("level"),
        "path": match.group("path"),
        "code": code,
        "duration_ms": int(match.group("duration_ms")),
    }

def parse_logs(path: str) -> list[LogRecord]:
    """Parse log entries from a file, skipping blank lines."""
    with open(path, 'r', encoding='utf-8') as file:
        logs = [parse_log(log) for log in file if log.strip()]

    return logs