import json
import logging
from pathlib import Path

import pytest

import main as cli


@pytest.mark.parametrize("mode", [
    "process",
    "analyze",
    "stats",
])
def test_cli_modes(mode, tmp_path: Path, monkeypatch) -> None:
    input_file = tmp_path / "server.log"
    output_file = tmp_path / "output.json"

    input_file.write_text(
        "[2026-12-01 10:00:00] [INFO] /api/users 200 120ms\n"
        "[2026-12-03 12:30:00] [ERROR] /api/users 500 234ms\n",
        encoding="utf-8",
    )

    logger = logging.getLogger("test.logcli")

    monkeypatch.setattr(
        cli,
        "setup_logging",
        lambda *args, **kwargs: logger,
    )

    result = cli.main([
        "-i", str(input_file),
        "-o", str(output_file),
        "-m", mode,
    ])

    assert result == 0
    assert output_file.exists()

    data = json.loads(output_file.read_text(encoding="utf-8"))

    if mode == "process":
        assert len(data) == 2

    elif mode == "analyze":
        assert data["total_errors"] == 1

    else:
        assert data["total_requests"] == 2
        assert data["average_response_time_ms"] == 177.0