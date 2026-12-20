from datetime import datetime

import pytest

from logcli.models import LogRecord


@pytest.fixture
def logs() -> list[LogRecord]:
    return [
        {
            "timestamp": datetime(2026, 12, 1, 10, 0, 0),
            "level": "INFO",
            "path": "/api/users",
            "code": 200,
            "duration_ms": 120,
        },
        {
            "timestamp": datetime(2026, 12, 3, 12, 30, 0),
            "level": "ERROR",
            "path": "/api/users",
            "code": 500,
            "duration_ms": 234,
        },
        {
            "timestamp": datetime(2026, 12, 5, 14, 0, 0),
            "level": "WARNING",
            "path": "/api/products",
            "code": 404,
            "duration_ms": 45,
        },
        {
            "timestamp": datetime(2026, 12, 7, 16, 15, 0),
            "level": "ERROR",
            "path": "/api/orders",
            "code": 500,
            "duration_ms": 312,
        },
        {
            "timestamp": datetime(2026, 12, 9, 23, 59, 59),
            "level": "INFO",
            "path": "/api/products",
            "code": 200,
            "duration_ms": 88,
        },
        {
            "timestamp": datetime(2026, 12, 11, 18, 45, 0),
            "level": "DEBUG",
            "path": "/health",
            "code": 200,
            "duration_ms": 15,
        },
    ]