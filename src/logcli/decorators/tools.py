import functools
import logging
import time
from collections.abc import Callable
from typing import Any

logger = logging.getLogger("logcli")

def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug("Calling %s", func.__name__)

        result = func(*args, **kwargs)

        logger.debug("Finished %s", func.__name__)

        return result

    return wrapper


def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1 # type: ignore
        return func(*args, **kwargs)

    wrapper.call_count = 0 # type: ignore
    return wrapper

def measure_time(func: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.debug(
                "%s executed in %.2f ms",
                func.__name__,
                elapsed_ms,
            )
            
    return wrapper