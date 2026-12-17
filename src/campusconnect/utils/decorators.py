"""Decorators using closures and functools.wraps for logging, timing, and caching."""

import inspect
import json
import logging
import time
from functools import wraps
from typing import Any, Callable

# Dedicated package logger (avoids noisy console output unless configured)
logger = logging.getLogger("campusconnect")
if not logger.handlers:
    logger.addHandler(logging.NullHandler())
logger.setLevel(logging.INFO)

# Registry of cache-clearing functions so data mutations can invalidate caches cleanly
_CACHE_CLEAR_CALLBACKS: list[Callable[[], None]] = []


def clear_all_caches() -> None:
    """Invalidate all functions decorated with @cache_result."""
    for clear_fn in _CACHE_CLEAR_CALLBACKS:
        clear_fn()


def _make_cache_key(args: tuple[Any, ...], kwargs: dict[str, Any]) -> str:
    """Build a deterministic string key even when arguments contain lists or dicts."""
    # Skip `self` when decorating instance methods if it has no state dependency,
    # or include its class name to distinguish services.
    normalized_args = []
    for index, arg in enumerate(args):
        if index == 0 and hasattr(arg, "__dict__") and not isinstance(arg, (dict, list, str, int, float, bool)):
            normalized_args.append(type(arg).__name__)
        else:
            normalized_args.append(arg)
    payload = {"args": normalized_args, "kwargs": kwargs}
    return json.dumps(payload, sort_keys=True, default=str)


def log_activity(func: Callable[..., Any]) -> Callable[..., Any]:
    """Log when a sync or async operation starts and completes."""
    if inspect.iscoroutinefunction(func):
        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            logger.info("Running async activity: %s", func.__name__)
            result = await func(*args, **kwargs)
            logger.info("Completed async activity: %s", func.__name__)
            return result

        return async_wrapper

    @wraps(func)
    def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.info("Running activity: %s", func.__name__)
        result = func(*args, **kwargs)
        logger.info("Completed activity: %s", func.__name__)
        return result

    return sync_wrapper


# Backward-compatible alias used by earlier modules
log_operation = log_activity


def execution_time(func: Callable[..., Any]) -> Callable[..., Any]:
    """Measure and log execution duration for sync and async functions."""
    if inspect.iscoroutinefunction(func):
        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            start = time.perf_counter()
            try:
                return await func(*args, **kwargs)
            finally:
                elapsed = time.perf_counter() - start
                async_wrapper.last_execution_time = elapsed  # type: ignore[attr-defined]
                logger.info("%s executed in %.4f seconds", func.__name__, elapsed)

        async_wrapper.last_execution_time = 0.0  # type: ignore[attr-defined]
        return async_wrapper

    @wraps(func)
    def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            sync_wrapper.last_execution_time = elapsed  # type: ignore[attr-defined]
            logger.info("%s executed in %.4f seconds", func.__name__, elapsed)

    sync_wrapper.last_execution_time = 0.0  # type: ignore[attr-defined]
    return sync_wrapper


def cache_result(func: Callable[..., Any]) -> Callable[..., Any]:
    """Closure-based cache decorator supporting cache invalidation for sync and async calls."""
    cache: dict[str, Any] = {}
    stats = {"hits": 0, "misses": 0}

    def cache_clear() -> None:
        cache.clear()
        stats["hits"] = 0
        stats["misses"] = 0

    def cache_info() -> dict[str, int]:
        return {"size": len(cache), "hits": stats["hits"], "misses": stats["misses"]}

    _CACHE_CLEAR_CALLBACKS.append(cache_clear)

    if inspect.iscoroutinefunction(func):
        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            key = _make_cache_key(args, kwargs)
            if key in cache:
                stats["hits"] += 1
                return cache[key]
            stats["misses"] += 1
            result = await func(*args, **kwargs)
            cache[key] = result
            return result

        async_wrapper.cache_clear = cache_clear  # type: ignore[attr-defined]
        async_wrapper.cache_info = cache_info  # type: ignore[attr-defined]
        return async_wrapper

    @wraps(func)
    def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        key = _make_cache_key(args, kwargs)
        if key in cache:
            stats["hits"] += 1
            return cache[key]
        stats["misses"] += 1
        result = func(*args, **kwargs)
        cache[key] = result
        return result

    sync_wrapper.cache_clear = cache_clear  # type: ignore[attr-defined]
    sync_wrapper.cache_info = cache_info  # type: ignore[attr-defined]
    return sync_wrapper
