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

def test_parse_logs_valid(tmp_path):
    file = tmp_path / "server.log"

    file.write_text(
        "[2026-12-07 14:32:01] [INFO] /api/users 200 120ms\n"
        "[2026-12-07 14:32:10] [ERROR] /api/users 500 234ms\n",
        encoding="utf-8"
    )

    expected = [
         {
            "timestamp": datetime(2026, 12, 7, 14, 32, 1),
            "level": "INFO",
            "path": "/api/users",
            "code": 200,
            "duration_ms": 120
        },
        {
            "timestamp": datetime(2026, 12, 7, 14, 32, 10),
            "level": "ERROR",
            "path": "/api/users",
            "code": 500,
            "duration_ms": 234
        }
    ]

    result = parse_logs(str(file))

    assert result == expected 

def test_parse_logs_empty_file(tmp_path):
    file = tmp_path / "empty.log"
    file.write_text("", encoding="utf-8")

    assert parse_logs(str(file)) == []

def test_parse_logs_missing_file(tmp_path):
    file = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        parse_logs(str(file))

def test_parse_logs_invalid_file(tmp_path):
    file = tmp_path / "server.log"

    file.write_text(
        "[2026-12-07 14:32:01] [INFO] /api/users 200 120ms\n"
        "invalid log\n",
        encoding="utf-8"
    )

    with pytest.raises(UnsupportedFormatError):
        parse_logs(str(file))