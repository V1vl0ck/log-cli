from copy import deepcopy
from pathlib import Path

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