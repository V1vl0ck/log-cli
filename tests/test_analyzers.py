from copy import deepcopy
from datetime import date
from pathlib import Path

import pytest

from logcli.analyzers import LogAnalyzer
from logcli.factories import (
    create_level_filter,
    create_pipeline,
    create_status_filter,
)
from logcli.models import LogRecord

LOG_TEXT = (
    "[2026-12-01 10:00:00] [INFO] /api/users 200 120ms\n"
    "[2026-12-03 12:30:00] [ERROR] /api/users 500 234ms\n"
)


def test_analyzer_init(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)

    assert isinstance(analyzer, LogAnalyzer)
    assert list(analyzer) == logs


def test_analyzer_from_string(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer.from_string(LOG_TEXT)

    assert isinstance(analyzer, LogAnalyzer)
    assert list(analyzer) == logs[:2]


def test_analyzer_from_file(
    logs: list[LogRecord],
    tmp_path: Path,
) -> None:
    file = tmp_path / "server.log"
    file.write_text(LOG_TEXT, encoding="utf-8")

    analyzer = LogAnalyzer.from_file(file)

    assert isinstance(analyzer, LogAnalyzer)
    assert list(analyzer) == logs[:2]


def test_analyzer_len(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)

    assert len(analyzer) == 6


def test_analyzer_str(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)

    assert str(analyzer) == "LogAnalyzer(records=6)"


def test_analyzer_iter(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)

    iterator = iter(analyzer)

    assert next(iterator) == logs[0]
    assert next(iterator) == logs[1]
    assert list(iterator) == logs[2:]


def test_analyzer_call(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)
    pipeline = create_pipeline([
        create_level_filter("INFO"),
        create_status_filter(200),
    ])
    expected = [logs[0], logs[4]]

    result = analyzer(pipeline)

    assert isinstance(result, LogAnalyzer)
    assert result is not analyzer
    assert list(result) == expected


def test_analyzer_empty() -> None:
    analyzer = LogAnalyzer([])

    assert len(analyzer) == 0
    assert list(analyzer) == []
    assert str(analyzer) == "LogAnalyzer(records=0)"


def test_analyzer_input_isolation(
    logs: list[LogRecord],
) -> None:
    expected = deepcopy(logs)
    analyzer = LogAnalyzer(logs)

    logs.clear()

    assert list(analyzer) == expected


def test_analyzer_call_does_not_modify_original(
    logs: list[LogRecord],
) -> None:
    analyzer = LogAnalyzer(logs)
    original = deepcopy(logs)
    level_filter = create_level_filter("ERROR")

    result = analyzer(level_filter)

    assert list(analyzer) == original
    assert list(result) == [original[1], original[3]]
    assert result is not analyzer

def test_analyzer_record_isolation(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)

    logs[0]["code"] = 404

    assert next(iter(analyzer))["code"] == 200

def test_analyzer_iterator_isolation(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)

    record = next(iter(analyzer))
    record["code"] = 404

    assert next(iter(analyzer))["code"] == 200

def test_count_by_status(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)
    expected = {200: 3, 500: 2, 404: 1}

    result = analyzer.count_by_status()

    assert result == expected


def test_count_by_status_empty() -> None:
    analyzer = LogAnalyzer([])

    assert analyzer.count_by_status() == {}


def test_most_frequent_path(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)
    expected = "/api/users"

    result = analyzer.most_frequent_path()

    assert result == expected


def test_most_frequent_path_empty() -> None:
    analyzer = LogAnalyzer([])

    assert analyzer.most_frequent_path() is None


def test_average_response_time(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)
    expected = 814 / 6

    result = analyzer.average_response_time()

    assert result == pytest.approx(expected)


def test_average_response_time_empty() -> None:
    analyzer = LogAnalyzer([])

    assert analyzer.average_response_time() is None


def test_errors_over_period(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)
    expected = [logs[1], logs[2]]

    result = analyzer.errors_over_period(
        start=date(2026, 12, 3),
        end=date(2026, 12, 5),
    )

    assert result == expected


def test_errors_without_bounds(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)
    expected = [logs[1], logs[2], logs[3]]

    result = analyzer.errors_over_period()

    assert result == expected


def test_errors_no_matches(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)

    result = analyzer.errors_over_period(
        start=date(2026, 12, 9),
        end=date(2026, 12, 11),
    )

    assert result == []


def test_errors_empty() -> None:
    analyzer = LogAnalyzer([])

    assert analyzer.errors_over_period() == []


def test_errors_invalid_range(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)

    with pytest.raises(ValueError):
        analyzer.errors_over_period(
            start=date(2026, 12, 10),
            end=date(2026, 12, 1),
        )


def test_errors_record_isolation(logs: list[LogRecord]) -> None:
    analyzer = LogAnalyzer(logs)

    result = analyzer.errors_over_period()
    result[0]["code"] = 200

    assert analyzer.errors_over_period() == [
        logs[1],
        logs[2],
        logs[3],
    ]