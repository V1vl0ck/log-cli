import logging

import pytest

from logcli.decorators import (
    count_calls,
    log_calls,
    measure_time,
)


def test_log_calls(caplog) -> None:
    caplog.set_level(logging.DEBUG, logger="logcli")

    @log_calls
    def add(a: int, b: int) -> int:
        return a + b

    result = add(2, 3)

    assert result == 5
    assert "Calling add" in caplog.messages
    assert "Finished add" in caplog.messages


def test_count_calls() -> None:
    @count_calls
    def example() -> None:
        pass

    assert example.call_count == 0 # type: ignore

    example()
    example()
    example()

    assert example.call_count == 3 # type: ignore


def test_count_calls_independent() -> None:
    @count_calls
    def first() -> None:
        pass

    @count_calls
    def second() -> None:
        pass

    first()
    first()
    second()

    assert first.call_count == 2 # type: ignore
    assert second.call_count == 1 # type: ignore


def test_measure_time(caplog) -> None:
    caplog.set_level(logging.DEBUG, logger="logcli")

    @measure_time
    def add(a: int, b: int) -> int:
        return a + b

    result = add(2, 3)

    assert result == 5
    assert "add executed in" in caplog.text
    assert "ms" in caplog.text


@pytest.mark.parametrize("decorator", [
    log_calls,
    count_calls,
    measure_time,
])
def test_decorators_return_value(decorator) -> None:
    @decorator
    def multiply(a: int, b: int) -> int:
        return a * b

    result = multiply(4, b=5)

    assert result == 20


@pytest.mark.parametrize("decorator", [
    log_calls,
    count_calls,
    measure_time,
])
def test_decorators_preserve_metadata(decorator) -> None:
    @decorator
    def example() -> None:
        """Example function."""

    assert example.__name__ == "example"
    assert example.__doc__ == "Example function."


@pytest.mark.parametrize("decorator", [
    log_calls,
    count_calls,
    measure_time,
])
def test_decorators_propagate_exception(decorator) -> None:
    @decorator
    def example() -> None:
        raise ValueError("Invalid value")

    with pytest.raises(ValueError):
        example()


def test_measure_time_on_failure(caplog) -> None:
    caplog.set_level(logging.DEBUG, logger="logcli")

    @measure_time
    def example() -> None:
        raise ValueError("Invalid value")

    with pytest.raises(ValueError):
        example()

    assert "example executed in" in caplog.text