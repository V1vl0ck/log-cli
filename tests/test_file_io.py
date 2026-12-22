from pathlib import Path

import pytest

from logcli.exceptions import LogReadError
from logcli.file_io import read_log_file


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