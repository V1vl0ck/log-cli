from datetime import date

import pytest

from logcli.factories import (
    create_date_range_filter,
    create_level_filter,
    create_path_filter,
    create_pipeline,
    create_status_filter,
)
from logcli.models import LogFilter, LogRecord


def test_level_filter(logs: list[LogRecord]):
    level_filter = create_level_filter("ERROR")
    expected = [logs[1], logs[3]]
    result = level_filter(logs)

    assert result == expected


def test_status_filter(logs: list[LogRecord]):
    status_filter = create_status_filter(200)
    expected = [logs[0], logs[4], logs[5]]
    result = status_filter(logs)

    assert result == expected


def test_path_filter(logs: list[LogRecord]):
    path_filter = create_path_filter('/api/users')
    expected = [logs[0], logs[1]]
    result = path_filter(logs)

    assert result == expected


def test_date_range_filter(logs: list[LogRecord]):
    date_range_filter = create_date_range_filter(date(2026, 12, 5), date(2026, 12, 9))
    expected = [logs[2], logs[3], logs[4]]
    result = date_range_filter(logs)
    
    assert result == expected


def test_date_range_filter_start(logs: list[LogRecord]):
    date_range_filter = create_date_range_filter(start=date(2026, 12, 5))
    expected = [logs[2], logs[3], logs[4], logs[5]]
    result = date_range_filter(logs)
    
    assert result == expected


def test_date_range_filter_end(logs: list[LogRecord]):
    date_range_filter = create_date_range_filter(end=date(2026, 12, 7))
    expected = [logs[0], logs[1], logs[2], logs[3]]
    result = date_range_filter(logs)
    
    assert result == expected


def test_date_range_filter_end_without_arg(logs: list[LogRecord]):
    date_range_filter = create_date_range_filter()
    expected = logs
    result = date_range_filter(logs)
    
    assert result == expected


def test_date_range_filter_invalid_range():
    with pytest.raises(ValueError):
        create_date_range_filter(
            date(2026, 12, 9),
            date(2026, 12, 5),
        )


def test_filters_independence(logs: list[LogRecord]) -> None:
    error_filter = create_level_filter("ERROR")
    info_filter = create_level_filter("INFO")

    assert error_filter(logs) == [logs[1], logs[3]]
    assert info_filter(logs) == [logs[0], logs[4]]
    assert error_filter(logs) == [logs[1], logs[3]]


@pytest.mark.parametrize("filter_func", [
    create_level_filter("ERROR"),
    create_status_filter(200),
    create_path_filter("/api"),
    create_date_range_filter(start=date(2026, 12, 5)),
])
def test_filters_empty_input(filter_func: LogFilter):
    assert filter_func([]) == []


@pytest.mark.parametrize("filter_func", [
    create_level_filter("CRITICAL"),
    create_status_filter(403),
    create_path_filter("/unknown"),
    create_date_range_filter(start=date(2027, 1, 1)),
])
def test_filters_no_matches(
    logs: list[LogRecord],
    filter_func: LogFilter,
) -> None:
    assert filter_func(logs) == []

def test_pipeline_single_filter(logs: list[LogRecord]) -> None:
    pipeline = create_pipeline([
        create_level_filter("ERROR"),
    ])
    expected = [logs[1], logs[3]]

    result = pipeline(logs)

    assert result == expected

def test_pipeline_multiple_filters(logs: list[LogRecord]) -> None:
    pipeline = create_pipeline([
        create_status_filter(200),
        create_path_filter("/api/users"),
    ])
    expected = [logs[0]]

    result = pipeline(logs)

    assert result == expected

def test_pipeline_empty_filters(logs: list[LogRecord]) -> None:
    pipeline = create_pipeline([])
    expected = logs.copy()

    result = pipeline(logs)

    assert result == expected
    assert result is not logs

def test_pipeline_empty_input() -> None:
    pipeline = create_pipeline([
        create_level_filter("ERROR"),
        create_status_filter(500),
    ])

    result = pipeline([])

    assert result == []

def test_pipeline_no_matches(logs: list[LogRecord]) -> None:
    pipeline = create_pipeline([
        create_level_filter("ERROR"),
        create_status_filter(200),
    ])

    result = pipeline(logs)

    assert result == []