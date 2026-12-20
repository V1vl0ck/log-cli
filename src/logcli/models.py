"""Data models for log entries."""

from collections.abc import Callable
from datetime import datetime
from typing import TypedDict


class LogRecord(TypedDict):
    """Represent a parsed web server log entry."""
    timestamp: datetime
    level: str
    path: str
    code: int
    duration_ms: int


LogFilter = Callable[[list[LogRecord]], list[LogRecord]]
    