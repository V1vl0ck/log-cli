"""Factories for filtering log records."""

from datetime import date

from logcli.models import LogFilter, LogRecord


def create_level_filter(level: str) -> LogFilter:
    """Create a filter by log level."""

    def level_filter(logs: list[LogRecord]) -> list[LogRecord]:
        return [log for log in logs if log["level"] == level]

    return level_filter

def create_status_filter(status_code: int) -> LogFilter:
    """Create a filter by HTTP status code."""

    def status_filter(logs: list[LogRecord]) -> list[LogRecord]:
        return [log for log in logs if log["code"] == status_code]

    return status_filter

def create_path_filter(path: str) -> LogFilter:
    """Create a filter by path."""

    def path_filter(logs: list[LogRecord]) -> list[LogRecord]:
        return [log for log in logs if log["path"] == path]

    return path_filter

def create_date_range_filter(
    start: date | None = None,
    end: date | None = None,
) -> LogFilter:
    """Create a filter by an inclusive date range."""
    
    if start is not None and end is not None and start > end:
        raise ValueError("Start date must not be later than end date")

    def date_range_filter(logs: list[LogRecord]) -> list[LogRecord]:
        return [
            log for log in logs
            if (start is None or log["timestamp"].date() >= start)
            and (end is None or log["timestamp"].date() <= end)
        ]

    return date_range_filter

def create_pipeline(filters: list[LogFilter]) -> LogFilter:
    """Create a pipeline that applies filters sequentially."""

    filters = filters.copy()

    def pipeline(logs: list[LogRecord]) -> list[LogRecord]:
        logs = logs.copy()

        for filter in filters:
            logs = filter(logs)

        return logs
    return pipeline