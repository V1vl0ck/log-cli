from datetime import datetime

import pytest

from logcli.exceptions import UnsupportedFormatError
from logcli.parser import parse_log, parse_logs


def test_parse_log_valid():
    line = "[2026-12-07 14:32:01] [INFO] /api/users 200 120ms"

    result = parse_log(line)

    assert result == {
        "timestamp": datetime(2026, 12, 7, 14, 32, 1),
        "level": "INFO",
        "path": "/api/users",
        "code": 200,
        "duration_ms": 120
    }

@pytest.mark.parametrize("line", [
    "",
    "invalid log",
    "[2026-12-07 14:32:01] [INFO] /api/users 200",
    "[2026-12-07 14:32:01] [UNKNOWN] /api/users 200 120ms",
    "[2026-12-07 14:32:01] [INFO] /api/users 999 120ms",
    "[2026-12-07 14:32:01] [INFO] /api/users 200 -120ms",
    "[2026-02-30 14:32:01] [INFO] /api/users 200 120ms",
    "[2026-12-07 14:32:01] [INFO] api/users 200 120ms"
])
def test_parse_log_invalid(line):
    with pytest.raises(UnsupportedFormatError):
        parse_log(line)

def test_parse_logs_valid() -> None:
    text = (
        "[2026-12-07 14:32:01] [INFO] /api/users 200 120ms\n"
        "[2026-12-07 14:32:10] [ERROR] /api/users 500 234ms\n"
    )

    expected = [
        {
            "timestamp": datetime(2026, 12, 7, 14, 32, 1),
            "level": "INFO",
            "path": "/api/users",
            "code": 200,
            "duration_ms": 120,
        },
        {
            "timestamp": datetime(2026, 12, 7, 14, 32, 10),
            "level": "ERROR",
            "path": "/api/users",
            "code": 500,
            "duration_ms": 234,
        },
    ]

    assert parse_logs(text) == expected


def test_parse_logs_empty() -> None:
    assert parse_logs("") == []


def test_parse_logs_blank_lines() -> None:
    text = (
        "\n"
        "[2026-12-07 14:32:01] [INFO] /api/users 200 120ms\n"
        "\n"
        "   \t\n"
        "[2026-12-07 14:32:10] [ERROR] /api/users 500 234ms\n"
        "\n"
    )

    result = parse_logs(text)

    assert len(result) == 2
    assert result[0]["code"] == 200
    assert result[1]["code"] == 500


def test_parse_logs_invalid() -> None:
    text = (
        "[2026-12-07 14:32:01] [INFO] /api/users 200 120ms\n"
        "invalid log\n"
    )

    with pytest.raises(UnsupportedFormatError):
        parse_logs(text)