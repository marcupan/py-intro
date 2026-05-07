"""Tests for Chapter 15: Functional Patterns."""

from __future__ import annotations

import time
from functools import partial, reduce
from itertools import batched, chain, pairwise

import pytest

from chapters.ch15_functional_patterns import (
    apply_twice,
    curry_binary,
    demonstrate_any_all,
    demonstrate_higher_order,
    demonstrate_itertools,
    demonstrate_partial,
    demonstrate_reduce,
    exercise_1_pipeline,
    exercise_2_memoize_with_ttl,
    greet,
    make_multiplier,
    pipe,
)


# ---------------------------------------------------------------------------
# functools.reduce
# ---------------------------------------------------------------------------

class TestReduce:
    def test_sum_via_reduce(self) -> None:
        import operator
        result = reduce(operator.add, [1, 2, 3, 4, 5], 0)
        assert result == 15

    def test_product_via_reduce(self) -> None:
        import operator
        result = reduce(operator.mul, [1, 2, 3, 4, 5], 1)
        assert result == 120

    def test_flatten_via_reduce(self) -> None:
        import operator
        nested = [[1, 2], [3, 4], [5, 6]]
        flat = reduce(operator.add, nested, [])
        assert flat == [1, 2, 3, 4, 5, 6]

    def test_reduce_smoke(self) -> None:
        """demonstrate_reduce() runs without exceptions."""
        demonstrate_reduce()


# ---------------------------------------------------------------------------
# functools.partial
# ---------------------------------------------------------------------------

class TestPartial:
    def test_partial_fixes_argument(self) -> None:
        def power(base: float, exp: float) -> float:
            return base ** exp

        square = partial(power, exp=2)
        assert square(4) == pytest.approx(16.0)

    def test_partial_smoke(self) -> None:
        """demonstrate_partial() runs without exceptions."""
        demonstrate_partial()


# ---------------------------------------------------------------------------
# functools.wraps -- metadata preservation
# ---------------------------------------------------------------------------

class TestWraps:
    def test_greet_name_preserved(self) -> None:
        """@wraps should preserve the original function name."""
        assert greet.__name__ == "greet"

    def test_greet_doc_preserved(self) -> None:
        """@wraps should preserve the original docstring."""
        assert greet.__doc__ is not None
        assert "greeting" in greet.__doc__

    def test_greet_returns_value(self) -> None:
        assert greet("Alice") == "Hello, Alice"


# ---------------------------------------------------------------------------
# Higher-order functions
# ---------------------------------------------------------------------------

class TestHigherOrder:
    def test_apply_twice(self) -> None:
        double = make_multiplier(2.0)
        # apply_twice(double, 3) == double(double(3)) == double(6) == 12
        assert apply_twice(double, 3) == pytest.approx(12.0)

    def test_make_multiplier(self) -> None:
        triple = make_multiplier(3.0)
        assert triple(7) == pytest.approx(21.0)

    def test_higher_order_smoke(self) -> None:
        demonstrate_higher_order()


# ---------------------------------------------------------------------------
# Currying
# ---------------------------------------------------------------------------

class TestCurrying:
    def test_curry_binary_add(self) -> None:
        def add(a: int, b: int) -> int:
            return a + b

        curried = curry_binary(add)
        add_five = curried(5)
        assert add_five(3) == 8
        assert add_five(10) == 15

    def test_curry_binary_concat(self) -> None:
        def concat(a: str, b: str) -> str:
            return a + b

        greet_fn = curry_binary(concat)("Hello, ")
        assert greet_fn("World") == "Hello, World"


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

class TestPipe:
    def test_pipe_single_function(self) -> None:
        result = pipe(5, lambda x: x * 2)
        assert result == 10

    def test_pipe_multiple_functions(self) -> None:
        result = pipe(
            3,
            lambda x: x + 1,  # 4
            lambda x: x * 2,  # 8
            lambda x: x - 1,  # 7
        )
        assert result == 7

    def test_pipe_no_functions_returns_value(self) -> None:
        result = pipe(42)
        assert result == 42

    def test_pipe_strings(self) -> None:
        result = pipe(
            "  Hello World  ",
            str.strip,
            str.lower,
        )
        assert result == "hello world"


# ---------------------------------------------------------------------------
# itertools
# ---------------------------------------------------------------------------

class TestItertools:
    def test_chain(self) -> None:
        result = list(chain([1, 2, 3], [4, 5, 6]))
        assert result == [1, 2, 3, 4, 5, 6]

    def test_pairwise(self) -> None:
        result = list(pairwise([1, 2, 3, 4]))
        assert result == [(1, 2), (2, 3), (3, 4)]

    def test_batched_full_chunks(self) -> None:
        result = [list(c) for c in batched(range(6), 2)]
        assert result == [[0, 1], [2, 3], [4, 5]]

    def test_batched_partial_last_chunk(self) -> None:
        result = [list(c) for c in batched(range(7), 3)]
        assert result == [[0, 1, 2], [3, 4, 5], [6]]

    def test_batched_empty_iterable(self) -> None:
        result = list(batched([], 3))
        assert result == []

    def test_itertools_smoke(self) -> None:
        """demonstrate_itertools() runs without exceptions."""
        demonstrate_itertools()


# ---------------------------------------------------------------------------
# Exercise 1: pipeline combinator
# ---------------------------------------------------------------------------

class TestExercise1Pipeline:
    def test_raises_not_implemented(self) -> None:
        with pytest.raises(NotImplementedError):
            exercise_1_pipeline(lambda x: x)(1)

    @pytest.mark.skip(reason="implement exercise first")
    def test_single_function(self) -> None:
        double = lambda x: x * 2
        transform = exercise_1_pipeline(double)
        assert transform(5) == 10

    @pytest.mark.skip(reason="implement exercise first")
    def test_two_functions(self) -> None:
        double = lambda x: x * 2
        add_one = lambda x: x + 1
        transform = exercise_1_pipeline(double, add_one)
        assert transform(3) == 7   # (3 * 2) + 1

    @pytest.mark.skip(reason="implement exercise first")
    def test_three_functions(self) -> None:
        transform = exercise_1_pipeline(
            lambda x: x + 1,
            lambda x: x * 2,
            lambda x: x - 3,
        )
        assert transform(4) == (4 + 1) * 2 - 3  # 7

    @pytest.mark.skip(reason="implement exercise first")
    def test_string_pipeline(self) -> None:
        transform = exercise_1_pipeline(str.strip, str.upper)
        assert transform("  hello  ") == "HELLO"

    @pytest.mark.skip(reason="implement exercise first")
    def test_no_functions_is_identity(self) -> None:
        identity = exercise_1_pipeline()
        assert identity(42) == 42


# ---------------------------------------------------------------------------
# Exercise 2: memoize with TTL
# ---------------------------------------------------------------------------

class TestExercise2MemoizeWithTtl:
    def test_raises_not_implemented(self) -> None:
        with pytest.raises(NotImplementedError):
            @exercise_2_memoize_with_ttl(ttl_seconds=1.0)
            def fn(x: int) -> int:
                return x

            fn(1)

    @pytest.mark.skip(reason="implement exercise first")
    def test_caches_result(self) -> None:
        call_count = 0

        @exercise_2_memoize_with_ttl(ttl_seconds=10.0)
        def expensive(n: int) -> int:
            nonlocal call_count
            call_count += 1
            return n * n

        assert expensive(5) == 25
        assert expensive(5) == 25   # should hit cache
        assert call_count == 1      # underlying function called only once

    @pytest.mark.skip(reason="implement exercise first")
    def test_different_args_cached_separately(self) -> None:
        call_count = 0

        @exercise_2_memoize_with_ttl(ttl_seconds=10.0)
        def fn(x: int) -> int:
            nonlocal call_count
            call_count += 1
            return x + 1

        fn(1)
        fn(2)
        fn(1)  # cached
        assert call_count == 2

    @pytest.mark.skip(reason="implement exercise first")
    def test_cache_expires_after_ttl(self) -> None:
        call_count = 0

        @exercise_2_memoize_with_ttl(ttl_seconds=0.05)
        def fn(x: int) -> int:
            nonlocal call_count
            call_count += 1
            return x

        fn(1)
        time.sleep(0.1)  # wait for TTL to expire
        fn(1)            # should call the function again
        assert call_count == 2

    @pytest.mark.skip(reason="implement exercise first")
    def test_wraps_preserves_name(self) -> None:
        @exercise_2_memoize_with_ttl(ttl_seconds=1.0)
        def my_function(x: int) -> int:
            """My docstring."""
            return x

        assert my_function.__name__ == "my_function"

    @pytest.mark.skip(reason="implement exercise first")
    def test_returns_fresh_value_after_expiry(self) -> None:
        """Verify the cache returns fresh data after TTL, not stale data."""
        results: list[int] = []

        @exercise_2_memoize_with_ttl(ttl_seconds=0.05)
        def fn() -> int:
            results.append(len(results))
            return len(results)

        first = fn()
        time.sleep(0.1)
        second = fn()  # cache expired -- should call fn again
        assert second != first or len(results) == 2
