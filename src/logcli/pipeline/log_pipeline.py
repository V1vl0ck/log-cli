from collections.abc import Iterable, Iterator

from logcli.decorators import measure_time
from logcli.factories import create_pipeline
from logcli.models import LogFilter, LogRecord


class LogPipeline:
    def __init__(self, filters: Iterable[LogFilter]) -> None:
        self._filters = list(filters)
        self._pipeline = create_pipeline(self._filters)

    @measure_time
    def process(self, logs: list[LogRecord]) -> list[LogRecord]:
        return self._pipeline(logs)

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self) -> Iterator[LogFilter]:
        return iter(self._filters)
    