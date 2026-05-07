"""Task definitions for concurrency benchmarking.

This module is COMPLETE — do not modify it.
It provides both CPU-bound and I/O-bound task functions for the runners to use.
"""
import asyncio
import time


def cpu_bound_task(n: int) -> int:
    """CPU-bound task: compute sum of squares up to n.

    Uses pure Python arithmetic — held back by the GIL.
    Good for demonstrating that threading does NOT speed up CPU work.
    """
    return sum(i * i for i in range(n))


def io_bound_task(sleep_seconds: float) -> str:
    """Blocking I/O-bound task: sleep to simulate network/disk wait.

    Releases the GIL during sleep, so threading CAN speed this up.
    """
    time.sleep(sleep_seconds)
    return f"Done after {sleep_seconds}s"


async def async_io_task(sleep_seconds: float) -> str:
    """Async I/O-bound task: cooperative sleep via asyncio.

    Yields control to the event loop during the await, allowing
    other coroutines to run concurrently on the same thread.
    """
    await asyncio.sleep(sleep_seconds)
    return f"Async done after {sleep_seconds}s"
