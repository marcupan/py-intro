"""Tests for concurrency_battle.runners module.

These tests are COMPLETE — implement the functions in runners.py to make them pass.

Test values are intentionally small (n=1_000, sleep=0.05s) to keep the
suite fast while still demonstrating concurrent speedup.
"""
import asyncio

import pytest

from concurrency_battle.runners import run_async, run_multiprocess, run_sequential, run_threaded
from concurrency_battle.tasks import cpu_bound_task, io_bound_task

# ---------------------------------------------------------------------------
# Reference results (computed from the task definition — not from runners)
# ---------------------------------------------------------------------------

SMALL_N = 1_000
EXPECTED_CPU = cpu_bound_task(SMALL_N)  # 332_833_500

SLEEP_TIME = 0.05  # seconds per task
N_TASKS = 4


# ---------------------------------------------------------------------------
# Correctness tests
# ---------------------------------------------------------------------------


def test_sequential_returns_correct_results() -> None:
    """run_sequential produces the same results as calling func directly."""
    args = [SMALL_N] * N_TASKS
    results, elapsed = run_sequential(cpu_bound_task, args)

    assert results == [EXPECTED_CPU] * N_TASKS
    assert elapsed > 0


def test_threaded_returns_correct_results() -> None:
    """run_threaded produces correct results and a positive elapsed time."""
    args = [SMALL_N] * N_TASKS
    results, elapsed = run_threaded(cpu_bound_task, args)

    assert results == [EXPECTED_CPU] * N_TASKS
    assert elapsed > 0


def test_multiprocess_returns_correct_results() -> None:
    """run_multiprocess produces correct results and a positive elapsed time."""
    args = [SMALL_N] * N_TASKS
    results, elapsed = run_multiprocess(cpu_bound_task, args, workers=2)

    assert results == [EXPECTED_CPU] * N_TASKS
    assert elapsed > 0


@pytest.mark.asyncio
async def test_async_returns_correct_results() -> None:
    """run_async produces results with the expected format."""
    sleep_times = [SLEEP_TIME] * N_TASKS
    results, elapsed = await run_async(sleep_times)

    assert len(results) == N_TASKS
    # Each result string should mention the sleep duration
    assert all(str(SLEEP_TIME) in r for r in results)
    assert elapsed > 0


# ---------------------------------------------------------------------------
# Performance tests (concurrent must beat sequential for I/O tasks)
# ---------------------------------------------------------------------------


def test_threaded_io_faster_than_sequential() -> None:
    """Threading should complete N I/O-bound tasks faster than sequential.

    Sequential time ≈ N * sleep_time.
    Threaded time ≈ sleep_time (tasks run in parallel).
    We assert threaded < sequential * 0.75 to give headroom for slow CI.
    """
    args = [SLEEP_TIME] * N_TASKS

    _, seq_time = run_sequential(io_bound_task, args)  # type: ignore[arg-type]
    _, thr_time = run_threaded(io_bound_task, args)  # type: ignore[arg-type]

    assert thr_time < seq_time * 0.75, (
        f"Threaded ({thr_time:.3f}s) was not faster than sequential ({seq_time:.3f}s)"
    )


@pytest.mark.asyncio
async def test_async_concurrent_faster_than_sequential() -> None:
    """Async gather should complete N tasks much faster than sequential sleep.

    Sequential time ≈ N * sleep_time.
    Async time ≈ sleep_time (all coroutines run concurrently).
    """
    sleep_times = [SLEEP_TIME] * N_TASKS

    # Sequential baseline using plain asyncio (not the runner)
    start = asyncio.get_event_loop().time()
    for t in sleep_times:
        await asyncio.sleep(t)
    seq_time = asyncio.get_event_loop().time() - start

    _, async_time = await run_async(sleep_times)

    assert async_time < seq_time * 0.75, (
        f"Async ({async_time:.3f}s) was not faster than sequential ({seq_time:.3f}s)"
    )
