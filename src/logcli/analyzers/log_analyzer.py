from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Self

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
