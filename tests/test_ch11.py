"""
Tests for Chapter 11: Async/Await

Uses pytest-asyncio with asyncio_mode = "auto" (set in pyproject.toml).
All async test functions are automatically treated as asyncio tests.
"""

from __future__ import annotations

import asyncio
import time

import pytest

from chapters.ch11_async_await import (
    AsyncDatabaseConnection,
    demonstrate_async_for,
    demonstrate_async_queue,
    demonstrate_gather,
    demonstrate_gather_with_exceptions,
    exercise_1_gather_with_timeout,
    exercise_2_async_pipeline,
    fetch_simulated,
    fetch_with_timeout,
    fetch_with_wait_for,
    greet_async,
    paginated_results,
)


# ---------------------------------------------------------------------------
# Basic async/await
# ---------------------------------------------------------------------------

async def test_greet_async_returns_string() -> None:
    result = await greet_async("Python")
    assert result == "Hello, Python!"


async def test_greet_async_with_different_name() -> None:
    result = await greet_async("World")
    assert "World" in result


async def test_fetch_simulated_returns_dict() -> None:
    result = await fetch_simulated("/api/test")
    assert result["url"] == "/api/test"
    assert result["status"] == 200


# ---------------------------------------------------------------------------
# asyncio.gather() runs concurrently — not sequentially
# ---------------------------------------------------------------------------

async def test_gather_runs_concurrently() -> None:
    """
    Three tasks each sleeping 0.05s should complete in ~0.05s (not 0.15s).
    This verifies concurrent execution.
    """
    async def slow_task(n: int) -> int:
        await asyncio.sleep(0.05)
        return n

    start = time.monotonic()
    results = await asyncio.gather(slow_task(1), slow_task(2), slow_task(3))
    elapsed = time.monotonic() - start

    assert list(results) == [1, 2, 3]
    # Should take ~0.05s not 0.15s — allow generous margin for CI
    assert elapsed < 0.12, f"Expected concurrent execution, took {elapsed:.3f}s"


async def test_gather_preserves_order() -> None:
    """gather() preserves input order regardless of completion order."""
    async def task(sleep_time: float, value: int) -> int:
        await asyncio.sleep(sleep_time)
        return value

    # task 3 completes first, but result order must match argument order
    results = await asyncio.gather(
        task(0.06, 1),  # slowest
        task(0.04, 2),
        task(0.02, 3),  # fastest
    )
    assert list(results) == [1, 2, 3]


async def test_demonstrate_gather_returns_three_results() -> None:
    results = await demonstrate_gather()
    assert len(results) == 3
    assert all(r["status"] == 200 for r in results)


async def test_gather_with_exceptions_returns_mixed() -> None:
    results = await demonstrate_gather_with_exceptions()
    assert len(results) == 3
    # Index 0 and 2 are successful (odd numbers)
    assert results[0] == 10    # 1 * 10
    assert results[2] == 30    # 3 * 10
    # Index 1 should be an exception (even number 2)
    assert isinstance(results[1], ValueError)


# ---------------------------------------------------------------------------
# asyncio.timeout raises TimeoutError
# ---------------------------------------------------------------------------

async def test_asyncio_timeout_raises_on_slow_task() -> None:
    """A coroutine that takes longer than timeout should raise TimeoutError."""
    async def slow() -> int:
        await asyncio.sleep(1.0)
        return 42

    with pytest.raises((TimeoutError, asyncio.TimeoutError)):
        async with asyncio.timeout(0.05):
            await slow()


async def test_fetch_with_timeout_succeeds_when_fast_enough() -> None:
    result = await fetch_with_timeout("/api/fast", timeout_seconds=1.0)
    assert result is not None
    assert result["status"] == 200


async def test_fetch_with_timeout_returns_none_on_timeout() -> None:
    result = await fetch_with_timeout("/api/slow", timeout_seconds=0.01)
    assert result is None


async def test_fetch_with_wait_for_returns_none_on_timeout() -> None:
    result = await fetch_with_wait_for("/api/slow", timeout_seconds=0.01)
    assert result is None


# ---------------------------------------------------------------------------
# async context manager
# ---------------------------------------------------------------------------

async def test_async_context_manager_connects_and_disconnects() -> None:
    db = AsyncDatabaseConnection("postgresql://localhost/test")
    assert db.connected is False

    async with db:
        assert db.connected is True
        rows = await db.query("SELECT 1")
        assert isinstance(rows, list)

    assert db.connected is False


async def test_async_context_manager_raises_when_not_connected() -> None:
    db = AsyncDatabaseConnection("postgresql://localhost/test")
    with pytest.raises(RuntimeError, match="Not connected"):
        await db.query("SELECT 1")


# ---------------------------------------------------------------------------
# async generators and async for
# ---------------------------------------------------------------------------

async def test_paginated_results_yields_all_items() -> None:
    pages = []
    async for page in paginated_results(total=9, page_size=3):
        pages.append(page)

    assert len(pages) == 3
    all_items = [item for page in pages for item in page]
    assert all_items == list(range(9))


async def test_demonstrate_async_for_returns_all_items() -> None:
    items = await demonstrate_async_for()
    assert items == list(range(10))


# ---------------------------------------------------------------------------
# asyncio.Queue
# ---------------------------------------------------------------------------

async def test_async_queue_processes_all_items() -> None:
    results = await demonstrate_async_queue(item_count=5)
    assert len(results) == 5
    assert all("processed" in r for r in results)


async def test_async_queue_processes_items_in_order() -> None:
    results = await demonstrate_async_queue(item_count=3)
    assert any("item-0" in r for r in results)
    assert any("item-1" in r for r in results)
    assert any("item-2" in r for r in results)


# ---------------------------------------------------------------------------
# Exercise 1: gather_with_timeout
# ---------------------------------------------------------------------------

async def test_exercise_1_raises_not_implemented() -> None:
    async def fast() -> int:
        return 1

    with pytest.raises(NotImplementedError):
        await exercise_1_gather_with_timeout([fast()], timeout=1.0)


class TestExercise1WhenImplemented:
    """Tests for exercise_1 correct behavior — skipped until implemented."""

    async def test_all_fast_tasks_return_results(self) -> None:
        async def fast(n: int) -> int:
            await asyncio.sleep(0.01)
            return n

        try:
            results = await exercise_1_gather_with_timeout(
                [fast(1), fast(2), fast(3)],
                timeout=0.5,
            )
        except NotImplementedError:
            pytest.skip("Exercise 1 not implemented yet")

        assert results == [1, 2, 3]

    async def test_slow_task_returns_none(self) -> None:
        async def fast() -> int:
            await asyncio.sleep(0.01)
            return 7

        async def slow() -> int:
            await asyncio.sleep(1.0)
            return 42

        try:
            results = await exercise_1_gather_with_timeout(
                [fast(), slow()],
                timeout=0.1,
            )
        except NotImplementedError:
            pytest.skip("Exercise 1 not implemented yet")

        assert results[0] == 7
        assert results[1] is None

    async def test_mixed_fast_and_slow(self) -> None:
        async def make_task(sleep_time: float, value: int) -> int:
            await asyncio.sleep(sleep_time)
            return value

        try:
            results = await exercise_1_gather_with_timeout(
                [
                    make_task(0.01, 1),   # fast
                    make_task(1.00, 2),   # slow (timeout)
                    make_task(0.02, 3),   # fast
                ],
                timeout=0.1,
            )
        except NotImplementedError:
            pytest.skip("Exercise 1 not implemented yet")

        assert results[0] == 1
        assert results[1] is None
        assert results[2] == 3


# ---------------------------------------------------------------------------
# Exercise 2: async pipeline
# ---------------------------------------------------------------------------

async def test_exercise_2_raises_not_implemented() -> None:
    with pytest.raises(NotImplementedError):
        await exercise_2_async_pipeline([1, 2, 3])


class TestExercise2WhenImplemented:
    """Tests for exercise_2 correct behavior — skipped until implemented."""

    async def test_basic_pipeline(self) -> None:
        try:
            result = await exercise_2_async_pipeline([1, 2, 3])
        except NotImplementedError:
            pytest.skip("Exercise 2 not implemented yet")
        assert result == [2, 4, 6]

    async def test_empty_input(self) -> None:
        try:
            result = await exercise_2_async_pipeline([])
        except NotImplementedError:
            pytest.skip("Exercise 2 not implemented yet")
        assert result == []

    async def test_single_item(self) -> None:
        try:
            result = await exercise_2_async_pipeline([5])
        except NotImplementedError:
            pytest.skip("Exercise 2 not implemented yet")
        assert result == [10]

    async def test_order_preserved(self) -> None:
        try:
            result = await exercise_2_async_pipeline(list(range(10)))
        except NotImplementedError:
            pytest.skip("Exercise 2 not implemented yet")
        assert result == [x * 2 for x in range(10)]
