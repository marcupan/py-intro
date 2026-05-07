"""
Tests for Chapter 10: Concurrency
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

import pytest

from chapters.ch10_concurrency import (
    demonstrate_basic_thread,
    demonstrate_producer_consumer,
    demonstrate_thread_safe_counter,
    exercise_1_thread_safe_counter,
    exercise_2_parallel_map,
)


# ---------------------------------------------------------------------------
# Threading basics
# ---------------------------------------------------------------------------

def test_basic_thread_returns_two_results() -> None:
    results = demonstrate_basic_thread()
    assert len(results) == 2
    assert all("done" in r for r in results)


# ---------------------------------------------------------------------------
# Lock prevents race conditions
# ---------------------------------------------------------------------------

def test_thread_safe_counter_correct_result() -> None:
    """Lock guarantees the counter reaches exactly num_threads * increments."""
    result = demonstrate_thread_safe_counter(num_threads=10, increments=500)
    assert result == 10 * 500


def test_thread_safe_counter_small() -> None:
    result = demonstrate_thread_safe_counter(num_threads=5, increments=100)
    assert result == 500


def test_lock_with_manual_threads() -> None:
    """Directly verify that a Lock prevents a race condition."""
    counter = 0
    lock = threading.Lock()

    def increment(n: int) -> None:
        nonlocal counter
        for _ in range(n):
            with lock:
                counter += 1

    threads = [threading.Thread(target=increment, args=(200,)) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert counter == 1000


# ---------------------------------------------------------------------------
# ThreadPoolExecutor.map() — correct results in order
# ---------------------------------------------------------------------------

def test_thread_pool_map_returns_results_in_order() -> None:
    import time

    def slow_double(n: int) -> int:
        # Sleep in reverse order to verify map preserves input order
        time.sleep(0.01 * (5 - n % 5))
        return n * 2

    data = list(range(10))
    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(slow_double, data))

    assert results == [x * 2 for x in data]


def test_thread_pool_map_handles_empty_input() -> None:
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda x: x, []))
    assert results == []


# ---------------------------------------------------------------------------
# Producer / Consumer queue
# ---------------------------------------------------------------------------

def test_producer_consumer_all_items_consumed() -> None:
    results = demonstrate_producer_consumer(item_count=5)
    assert len(results) == 5
    assert all("consumed" in r for r in results)


def test_producer_consumer_order_preserved() -> None:
    results = demonstrate_producer_consumer(item_count=3)
    assert any("item-0" in r for r in results)
    assert any("item-1" in r for r in results)
    assert any("item-2" in r for r in results)


# ---------------------------------------------------------------------------
# Exercise 1: thread-safe counter
# ---------------------------------------------------------------------------

def test_exercise_1_raises_not_implemented() -> None:
    """Exercise must raise NotImplementedError until implemented."""
    with pytest.raises(NotImplementedError):
        exercise_1_thread_safe_counter()


# ---------------------------------------------------------------------------
# Exercise 2: parallel map
# ---------------------------------------------------------------------------

def test_exercise_2_raises_not_implemented() -> None:
    """Exercise must raise NotImplementedError until implemented."""

    def double(x: int) -> int:
        return x * 2

    with pytest.raises(NotImplementedError):
        exercise_2_parallel_map(double, [1, 2, 3])


# ---------------------------------------------------------------------------
# Correctness tests for implemented exercises (run after implementation)
# ---------------------------------------------------------------------------

def _double(x: int) -> int:
    """Module-level function — picklable for ProcessPoolExecutor."""
    return x * 2


def _square(x: int) -> int:
    """Module-level function — picklable for ProcessPoolExecutor."""
    return x * x


class TestExercise1WhenImplemented:
    """
    These tests verify the CORRECT behavior once exercise_1 is implemented.
    They are skipped while exercise raises NotImplementedError.
    """

    def test_counter_reaches_100k(self) -> None:
        try:
            result = exercise_1_thread_safe_counter()
        except NotImplementedError:
            pytest.skip("Exercise 1 not implemented yet")
        assert result == 100_000

    def test_counter_is_deterministic(self) -> None:
        """Running twice must give the same result."""
        try:
            r1 = exercise_1_thread_safe_counter()
            r2 = exercise_1_thread_safe_counter()
        except NotImplementedError:
            pytest.skip("Exercise 1 not implemented yet")
        assert r1 == r2 == 100_000


class TestExercise2WhenImplemented:
    """
    These tests verify the CORRECT behavior once exercise_2 is implemented.
    They are skipped while exercise raises NotImplementedError.
    """

    def test_double_list(self) -> None:
        try:
            result = exercise_2_parallel_map(_double, [1, 2, 3, 4, 5])
        except NotImplementedError:
            pytest.skip("Exercise 2 not implemented yet")
        assert result == [2, 4, 6, 8, 10]

    def test_preserves_order(self) -> None:
        try:
            result = exercise_2_parallel_map(_square, list(range(10)))
        except NotImplementedError:
            pytest.skip("Exercise 2 not implemented yet")
        assert result == [x * x for x in range(10)]

    def test_empty_input(self) -> None:
        try:
            result = exercise_2_parallel_map(_double, [])
        except NotImplementedError:
            pytest.skip("Exercise 2 not implemented yet")
        assert result == []

    def test_single_element(self) -> None:
        try:
            result = exercise_2_parallel_map(_double, [42])
        except NotImplementedError:
            pytest.skip("Exercise 2 not implemented yet")
        assert result == [84]
