"""Concurrency runners: sequential, threading, multiprocessing, asyncio.

Each runner executes a list of tasks and returns (results, elapsed_seconds).
Implement the TODO blocks below.
"""
import asyncio
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from typing import TypeVar

from concurrency_battle.tasks import async_io_task

T = TypeVar("T")


def run_sequential(func: Callable[[int], T], args: list[int]) -> tuple[list[T], float]:
    """Run func sequentially for each arg in args.

    Args:
        func: A callable that accepts a single int argument
        args: List of arguments — each is passed to func one at a time

    Returns:
        (results, elapsed_seconds) where results preserves the order of args
    """

    start = time.time()

    result = [func(arg) for arg in args]

    elapsed = time.time() - start

    return result, elapsed


def run_threaded(
        func: Callable[[int], T], args: list[int], workers: int = 4
) -> tuple[list[T], float]:
    """Run func concurrently using a ThreadPoolExecutor.

    Good for I/O-bound tasks — threads release the GIL while waiting.
    For CPU-bound tasks, threading offers no speedup (GIL contention).

    Args:
        func: A callable that accepts a single int argument
        args: List of arguments
        workers: Maximum number of worker threads

    Returns:
        (results, elapsed_seconds) — results order matches args order
    """

    start = time.time()

    with ThreadPoolExecutor(max_workers=workers) as executor:
        result = list(executor.map(func, args))

    elapsed = time.time() - start

    return result, elapsed


def run_multiprocess(
        func: Callable[[int], T], args: list[int], workers: int = 4
) -> tuple[list[T], float]:
    """Run func in separate processes using ProcessPoolExecutor.

    Each worker process has its own GIL — true parallelism for CPU-bound work.
    Function and args must be picklable (top-level functions work fine).

    Args:
        func: A callable that accepts a single int argument
        args: List of arguments
        workers: Maximum number of worker processes

    Returns:
        (results, elapsed_seconds) — results order matches args order
    """

    start = time.time()

    with ProcessPoolExecutor(max_workers=workers) as executor:
        result = list(executor.map(func, args))

    elapsed = time.time() - start

    return result, elapsed


async def run_async(sleep_times: list[float]) -> tuple[list[str], float]:
    """Run async_io_task for each sleep time using asyncio.gather.

    All tasks run concurrently on the same event loop — zero OS-thread overhead.

    Args:
        sleep_times: List of sleep durations (floats) for each async task

    Returns:
        (results, elapsed_seconds) — results order matches sleep_times order
    """

    start = time.time()

    result = await asyncio.gather(
        *[
            async_io_task(sleep_time)
            for sleep_time in sleep_times
        ]
    )

    elapsed = time.time() - start

    return result, elapsed
