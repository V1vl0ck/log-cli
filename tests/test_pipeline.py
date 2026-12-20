import pytest

from logcli.factories import (
    create_level_filter,
    create_path_filter,
    create_status_filter,
)
from logcli.models import LogRecord
from logcli.pipeline import LogPipeline


def test_pipeline_process(logs: list[LogRecord]) -> None:
    pipeline = LogPipeline([
        create_status_filter(200),
        create_path_filter("/api/users"),
    ])
    expected = [logs[0]]

    result = pipeline.process(logs)

    assert result == expected


def test_pipeline_len() -> None:
    pipeline = LogPipeline([
        create_level_filter("ERROR"),
        create_status_filter(500),
    ])

    assert len(pipeline) == 2


def test_pipeline_iter() -> None:
    filters = [
        create_level_filter("ERROR"),
        create_status_filter(500),
    ]
    pipeline = LogPipeline(filters)

    assert list(pipeline) == filters


def test_pipeline_without_filters(logs: list[LogRecord]) -> None:
    pipeline = LogPipeline([])

    assert len(pipeline) == 0
    assert pipeline.process(logs) == logs
    assert list(pipeline) == []


def test_pipeline_filters_isolation(logs: list[LogRecord]) -> None:
    filters = [create_level_filter("ERROR")]
    pipeline = LogPipeline(filters)

    filters.clear()

    assert len(pipeline) == 1
    assert pipeline.process(logs) == [logs[1], logs[3]]
