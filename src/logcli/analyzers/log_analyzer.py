from collections import Counter
from collections.abc import Iterable, Iterator
from datetime import date
from pathlib import Path
from typing import Self

from logcli.factories import create_date_range_filter
from logcli.file_io import read_log_file
from logcli.models import LogFilter, LogRecord
from logcli.parser import parse_logs


class LogAnalyzer:
    def __init__(self, logs: Iterable[LogRecord]) -> None:
        self._logs = [log.copy() for log in logs]

    @classmethod
    def from_string(cls, text: str) -> Self:
        logs = parse_logs(text)
        return cls(logs)

    @classmethod
    def from_file(cls, path: str | Path) -> Self:
        text = read_log_file(path)
        return cls.from_string(text)

    def __call__(self, filter: LogFilter) -> Self:
        logs = list(self)
        filtered_logs = filter(logs)
        return type(self)(filtered_logs)


    def __len__(self) -> int:
        return len(self._logs)

    def __str__(self) -> str:
        return f"LogAnalyzer(records={len(self._logs)})"

    def __iter__(self) -> Iterator[LogRecord]:
        return (log.copy() for log in self._logs)

    def count_by_status(self) -> dict[int, int]:
         return dict(Counter(log["code"] for log in self._logs))

    def most_frequent_path(self) -> str | None:
        if not self._logs:
            return None

        paths = Counter(log["path"] for log in self._logs)

        return paths.most_common(1)[0][0]

    def average_response_time(self) -> float | None:
        if not self._logs:
            return None

        total = sum(log["duration_ms"] for log in self._logs)

        return total / len(self._logs)

    def errors_over_period(
        self,
        start: date | None = None,
        end: date | None = None,
    ) -> list[LogRecord]:
        date_range_filter = create_date_range_filter(start=start, end=end)

        filtered_logs = date_range_filter(self._logs)

        return [
            log.copy()
            for log in filtered_logs
            if 400 <= log["code"] <= 599
        ]