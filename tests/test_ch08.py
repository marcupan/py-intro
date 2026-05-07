"""Tests for Chapter 08: Decorators & Context Managers."""

import functools
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from chapters.ch08_decorators_context import (
    CallCounter,
    ManagedResource,
    TempDirectory,
    Timer,
    add,
    apply_twice,
    bold,
    factorial,
    fibonacci,
    greet,
    italic,
    make_adder,
    make_counter,
    managed_transaction,
    memoize,
    repeat,
    retry,
    styled_text,
    temp_directory,
    timer_v2,
    uppercase,
)


# ---------------------------------------------------------------------------
# Higher-order functions
# ---------------------------------------------------------------------------

class TestHigherOrderFunctions:
    def test_apply_twice_lambda(self) -> None:
        assert apply_twice(lambda x: x + 3, 10) == 16

    def test_apply_twice_function(self) -> None:
        def double(x: int) -> int:
            return x * 2
        assert apply_twice(double, 3) == 12

    def test_make_adder_creates_specific_adder(self) -> None:
        add5 = make_adder(5)
        assert add5(10) == 15
        assert add5(0) == 5

    def test_two_adders_are_independent(self) -> None:
        add3 = make_adder(3)
        add7 = make_adder(7)
        assert add3(10) == 13
        assert add7(10) == 17


# ---------------------------------------------------------------------------
# Closures and nonlocal
# ---------------------------------------------------------------------------

class TestCounter:
    def test_counter_increments(self) -> None:
        counter = make_counter()
        assert counter() == 1
        assert counter() == 2
        assert counter() == 3

    def test_counters_are_independent(self) -> None:
        c1 = make_counter()
        c2 = make_counter(start=10)
        c1()   # 1
        c1()   # 2
        assert c2() == 11   # independent from c1

    def test_counter_with_start(self) -> None:
        counter = make_counter(start=5)
        assert counter() == 6


# ---------------------------------------------------------------------------
# @uppercase decorator
# ---------------------------------------------------------------------------

class TestUppercaseDecorator:
    def test_greet_is_uppercased(self) -> None:
        assert greet("world") == "HELLO, WORLD"

    def test_greet_name_preserved(self) -> None:
        # functools.wraps must preserve __name__
        assert greet.__name__ == "greet"

    def test_greet_docstring_preserved(self) -> None:
        assert greet.__doc__ is not None
        assert "greeting" in greet.__doc__.lower()


# ---------------------------------------------------------------------------
# @repeat decorator factory
# ---------------------------------------------------------------------------

class TestRepeatDecorator:
    def test_repeats_three_times(self) -> None:
        calls: list[int] = []

        @repeat(times=3)
        def record() -> None:
            calls.append(1)

        record()
        assert len(calls) == 3

    def test_repeat_once(self) -> None:
        calls: list[int] = []

        @repeat(times=1)
        def record() -> None:
            calls.append(1)

        record()
        assert len(calls) == 1


# ---------------------------------------------------------------------------
# Stacking decorators
# ---------------------------------------------------------------------------

class TestStackingDecorators:
    def test_styled_text_has_bold_and_italic(self) -> None:
        result = styled_text("hello")
        assert "<b>" in result
        assert "<i>" in result
        assert "hello" in result

    def test_bold_outside_italic(self) -> None:
        # @bold is outermost, so <b> wraps <i>
        result = styled_text("hello")
        assert result.startswith("<b>")
        assert result.endswith("</b>")
        assert "<i>hello</i>" in result


# ---------------------------------------------------------------------------
# Class-based decorator — CallCounter
# ---------------------------------------------------------------------------

class TestCallCounter:
    def test_counts_calls(self) -> None:
        initial = add.call_count
        add(1, 2)
        add(3, 4)
        assert add.call_count == initial + 2

    def test_function_still_works(self) -> None:
        assert add(2, 3) == 5

    def test_is_callable(self) -> None:
        assert callable(add)


# ---------------------------------------------------------------------------
# timer_v2 decorator
# ---------------------------------------------------------------------------

class TestTimerDecorator:
    def test_decorated_function_returns_correct_result(self) -> None:
        @timer_v2
        def square(n: int) -> int:
            return n * n

        assert square(5) == 25

    def test_elapsed_time_recorded(self) -> None:
        @timer_v2
        def slow() -> None:
            time.sleep(0.01)

        slow()
        assert slow.last_call_seconds >= 0.005  # type: ignore[attr-defined]

    def test_name_preserved(self) -> None:
        @timer_v2
        def my_func() -> None:
            pass

        assert my_func.__name__ == "my_func"


# ---------------------------------------------------------------------------
# @retry decorator
# ---------------------------------------------------------------------------

class TestRetryDecorator:
    def test_succeeds_on_first_try(self) -> None:
        @retry(times=3)
        def always_ok() -> int:
            return 42

        assert always_ok() == 42

    def test_retries_on_failure(self) -> None:
        attempts = [0]

        @retry(times=3)
        def fails_twice() -> str:
            attempts[0] += 1
            if attempts[0] < 3:
                raise ValueError("not yet")
            return "ok"

        result = fails_twice()
        assert result == "ok"
        assert attempts[0] == 3

    def test_raises_after_max_attempts(self) -> None:
        @retry(times=2)
        def always_fails() -> None:
            raise RuntimeError("fail")

        with pytest.raises(RuntimeError):
            always_fails()

    def test_only_catches_specified_exceptions(self) -> None:
        @retry(times=3, exceptions=(ValueError,))
        def raises_type_error() -> None:
            raise TypeError("unexpected type")

        # TypeError is not in the exceptions tuple — should not retry
        with pytest.raises(TypeError):
            raises_type_error()


# ---------------------------------------------------------------------------
# lru_cache fibonacci
# ---------------------------------------------------------------------------

class TestLruCache:
    def test_fibonacci_correct_values(self) -> None:
        expected = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
        for i, val in enumerate(expected):
            assert fibonacci(i) == val

    def test_cache_is_populated(self) -> None:
        fibonacci(10)
        info = fibonacci.cache_info()
        assert info.currsize > 0

    def test_factorial_correct(self) -> None:
        assert factorial(5) == 120
        assert factorial(0) == 1
        assert factorial(10) == 3628800


# ---------------------------------------------------------------------------
# Timer context manager
# ---------------------------------------------------------------------------

class TestTimerContextManager:
    def test_elapsed_is_non_negative(self) -> None:
        with Timer() as t:
            pass
        assert t.elapsed >= 0

    def test_elapsed_measures_time(self) -> None:
        with Timer() as t:
            time.sleep(0.01)
        assert t.elapsed >= 0.005

    def test_timer_is_returned_from_enter(self) -> None:
        timer = Timer()
        with timer as t:
            assert t is timer


# ---------------------------------------------------------------------------
# ManagedResource context manager
# ---------------------------------------------------------------------------

class TestManagedResource:
    def test_resource_open_inside_with(self) -> None:
        res = ManagedResource("test")
        with res as r:
            assert r.is_open is True

    def test_resource_closed_after_with(self) -> None:
        res = ManagedResource("test")
        with res:
            pass
        assert res.is_open is False

    def test_resource_closed_on_exception(self) -> None:
        res = ManagedResource("test")
        with pytest.raises(ValueError):
            with res:
                raise ValueError("error inside with")
        assert res.is_open is False


# ---------------------------------------------------------------------------
# @contextmanager temp_directory
# ---------------------------------------------------------------------------

class TestTempDirectoryContextManager:
    def test_directory_exists_inside_block(self) -> None:
        with temp_directory() as tmpdir:
            assert tmpdir.exists()
            assert tmpdir.is_dir()

    def test_directory_removed_after_block(self) -> None:
        with temp_directory() as tmpdir:
            path = tmpdir   # save reference
        assert not path.exists()

    def test_directory_removed_on_exception(self) -> None:
        tmpdir_path: Path | None = None
        with pytest.raises(RuntimeError):
            with temp_directory() as tmpdir:
                tmpdir_path = tmpdir
                raise RuntimeError("error inside")
        assert tmpdir_path is not None
        assert not tmpdir_path.exists()

    def test_prefix_used(self) -> None:
        with temp_directory(prefix="mytest_") as tmpdir:
            assert tmpdir.name.startswith("mytest_")

    def test_can_create_files_inside(self) -> None:
        with temp_directory() as tmpdir:
            (tmpdir / "hello.txt").write_text("world")
            assert (tmpdir / "hello.txt").read_text() == "world"


# ---------------------------------------------------------------------------
# managed_transaction context manager
# ---------------------------------------------------------------------------

class TestManagedTransaction:
    def test_commits_on_success(self) -> None:
        db: dict[str, object] = {"balance": 100}
        with managed_transaction(db) as txn:
            txn["balance"] = 200
        assert db["balance"] == 200

    def test_rolls_back_on_exception(self) -> None:
        db: dict[str, object] = {"balance": 100}
        with pytest.raises(ValueError):
            with managed_transaction(db) as txn:
                txn["balance"] = 0
                raise ValueError("payment failed")
        assert db["balance"] == 100   # rolled back


# ---------------------------------------------------------------------------
# Exercise 1: memoize
# ---------------------------------------------------------------------------

class TestExercise1Memoize:
    def test_raises_not_implemented(self) -> None:
        with pytest.raises(NotImplementedError):
            @memoize
            def dummy(n: int) -> int:
                return n

            dummy(1)

    @pytest.mark.skip(reason="implement exercise first")
    def test_function_called_once_for_same_args(self) -> None:
        call_count = [0]

        @memoize
        def expensive(n: int) -> int:
            call_count[0] += 1
            return n * n

        expensive(5)
        expensive(5)
        expensive(5)
        assert call_count[0] == 1   # computed only once

    @pytest.mark.skip(reason="implement exercise first")
    def test_different_args_both_computed(self) -> None:
        call_count = [0]

        @memoize
        def f(n: int) -> int:
            call_count[0] += 1
            return n

        f(1)
        f(2)
        assert call_count[0] == 2

    @pytest.mark.skip(reason="implement exercise first")
    def test_cache_attribute_exists(self) -> None:
        @memoize
        def f(n: int) -> int:
            return n

        f(1)
        assert hasattr(f, "cache")
        assert isinstance(f.cache, dict)  # type: ignore[attr-defined]

    @pytest.mark.skip(reason="implement exercise first")
    def test_cache_stores_result(self) -> None:
        @memoize
        def f(n: int) -> int:
            return n * 10

        f(7)
        assert (7,) in f.cache   # type: ignore[attr-defined]
        assert f.cache[(7,)] == 70  # type: ignore[attr-defined]

    @pytest.mark.skip(reason="implement exercise first")
    def test_preserves_function_name(self) -> None:
        @memoize
        def my_function(n: int) -> int:
            return n

        assert my_function.__name__ == "my_function"


# ---------------------------------------------------------------------------
# Exercise 2: TempDirectory
# ---------------------------------------------------------------------------

class TestExercise2TempDirectory:
    def test_enter_raises_not_implemented(self) -> None:
        td = TempDirectory()
        with pytest.raises(NotImplementedError):
            td.__enter__()

    @pytest.mark.skip(reason="implement exercise first")
    def test_dir_exists_inside_with(self) -> None:
        with TempDirectory() as tmpdir:
            assert tmpdir.exists()
            assert tmpdir.is_dir()

    @pytest.mark.skip(reason="implement exercise first")
    def test_dir_deleted_after_with(self) -> None:
        with TempDirectory() as tmpdir:
            saved = tmpdir
        assert not saved.exists()

    @pytest.mark.skip(reason="implement exercise first")
    def test_prefix_applied(self) -> None:
        with TempDirectory(prefix="my_prefix_") as tmpdir:
            assert tmpdir.name.startswith("my_prefix_")

    @pytest.mark.skip(reason="implement exercise first")
    def test_dir_deleted_on_exception(self) -> None:
        saved: Path | None = None
        with pytest.raises(RuntimeError):
            with TempDirectory() as tmpdir:
                saved = tmpdir
                raise RuntimeError("test")
        assert saved is not None
        assert not saved.exists()

    @pytest.mark.skip(reason="implement exercise first")
    def test_path_attribute_set(self) -> None:
        td = TempDirectory()
        with td as tmpdir:
            assert td.path is not None
            assert td.path == tmpdir

    @pytest.mark.skip(reason="implement exercise first")
    def test_can_write_files_inside(self) -> None:
        with TempDirectory() as tmpdir:
            f = tmpdir / "test.txt"
            f.write_text("hello")
            assert f.read_text() == "hello"
