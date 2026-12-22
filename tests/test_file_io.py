from pathlib import Path

import pytest

import json

from logcli.exceptions import LogReadError, LogWriteError
from logcli.file_io import read_log_file, write_json
from logcli.models import LogRecord


def test_read_log_file_valid(tmp_path: Path) -> None:
    file = tmp_path / "server.log"
    text = "[2026-12-07 14:32:01] [INFO] /api/users 200 120ms\n"

    file.write_text(text, encoding="utf-8")

    assert read_log_file(file) == text


def test_read_log_file_string_path(tmp_path: Path) -> None:
    file = tmp_path / "server.log"
    file.write_text("test log", encoding="utf-8")

    assert read_log_file(str(file)) == "test log"


def test_read_log_file_empty(tmp_path: Path) -> None:
    file = tmp_path / "empty.log"
    file.write_text("", encoding="utf-8")

    assert read_log_file(file) == ""


def test_read_log_file_missing(tmp_path: Path) -> None:
    file = tmp_path / "missing.log"

    with pytest.raises(LogReadError):
        read_log_file(file)


def test_read_log_file_directory(tmp_path: Path) -> None:
    with pytest.raises(LogReadError):
        read_log_file(tmp_path)


def test_read_log_file_invalid_encoding(tmp_path: Path) -> None:
    file = tmp_path / "invalid.log"
    file.write_bytes(b"\xff")

    with pytest.raises(LogReadError):
        read_log_file(file)

def test_write_json_valid(tmp_path: Path) -> None:
    file = tmp_path / "output.json"
    data = {"code": 200, "duration_ms": 120}

    write_json(str(file), data)

    result = json.loads(file.read_text(encoding="utf-8"))

    assert result == data


def test_write_json_logs(
    tmp_path: Path,
    logs: list[LogRecord],
) -> None:
    file = tmp_path / "output.json"

    expected = [
        {
            **logs[0],
            "timestamp": "2026-12-01 10:00:00",
        }
    ]

    write_json(file, [logs[0]])

    result = json.loads(file.read_text(encoding="utf-8"))

    assert result == expected


def test_write_json_nested_data(
    tmp_path: Path,
    logs: list[LogRecord],
) -> None:
    file = tmp_path / "output.json"

    data = {
        "total_errors": 1,
        "errors": [logs[1]],
    }

    expected = {
        "total_errors": 1,
        "errors": [
            {
                **logs[1],
                "timestamp": "2026-12-03 12:30:00",
            }
        ],
    }

    write_json(file, data)

    result = json.loads(file.read_text(encoding="utf-8"))

    assert result == expected


def test_write_json_empty(tmp_path: Path) -> None:
    file = tmp_path / "output.json"

    write_json(file, [])

    result = json.loads(file.read_text(encoding="utf-8"))

    assert result == []


def test_write_json_unicode(tmp_path: Path) -> None:
    file = tmp_path / "output.json"
    data = {"message": "Привет"}

    write_json(file, data)

    text = file.read_text(encoding="utf-8")

    assert "Привет" in text
    assert json.loads(text) == data


def test_write_json_overwrite(tmp_path: Path) -> None:
    file = tmp_path / "output.json"

    write_json(file, {"code": 200})
    write_json(file, {"code": 500})

    result = json.loads(file.read_text(encoding="utf-8"))

    assert result == {"code": 500}


def test_write_json_invalid_path(tmp_path: Path) -> None:
    with pytest.raises(LogWriteError):
        write_json(tmp_path, {"code": 200})


def test_write_json_unsupported_type(tmp_path: Path) -> None:
    file = tmp_path / "output.json"

    with pytest.raises(TypeError):
        write_json(file, {"value": object()})

    assert not file.exists()