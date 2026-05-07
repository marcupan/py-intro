"""Tests for Chapter 07: Iterators & Generators."""

import itertools
import sys

import pytest

from chapters.ch07_iterators_generators import (
    CountUp,
    chain_generators,
    compare_memory,
    demonstrate_itertools,
    demonstrate_iterator_protocol,
    exercise_1_range_gen,
    exercise_2_running_average,
    fibonacci_gen,
    first_even,
    flatten,
    natural_numbers,
    pipeline_example,
    read_lines_chunked,
    running_total,
    take,
)


# ---------------------------------------------------------------------------
# Iterator protocol — CountUp
# ---------------------------------------------------------------------------

class TestCountUp:
    def test_iterates_correct_range(self) -> None:
        assert list(CountUp(1, 5)) == [1, 2, 3, 4, 5]

    def test_single_element(self) -> None:
        assert list(CountUp(3, 3)) == [3]

    def test_empty_when_start_exceeds_stop(self) -> None:
        assert list(CountUp(5, 3)) == []

    def test_can_be_used_in_for_loop(self) -> None:
        result = []
        for n in CountUp(1, 3):
            result.append(n)
        assert result == [1, 2, 3]

    def test_raises_stop_iteration_when_exhausted(self) -> None:
        c = CountUp(1, 1)
        assert next(c) == 1
        with pytest.raises(StopIteration):
            next(c)

    def test_iter_returns_self(self) -> None:
        c = CountUp(1, 3)
        assert iter(c) is c


class TestDemonstrateIteratorProtocol:
    def test_returns_1_to_5(self) -> None:
        assert demonstrate_iterator_protocol() == [1, 2, 3, 4, 5]


# ---------------------------------------------------------------------------
# Generator functions
# ---------------------------------------------------------------------------

class TestFibonacciGen:
    def test_first_10_fibonacci(self) -> None:
        result = list(itertools.islice(fibonacci_gen(), 10))
        assert result == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]

    def test_is_infinite(self) -> None:
        # Can take 100 values without exhausting
        result = list(itertools.islice(fibonacci_gen(), 100))
        assert len(result) == 100

    def test_first_element_is_zero(self) -> None:
        first = next(fibonacci_gen())
        assert first == 0


# ---------------------------------------------------------------------------
# Generator memory efficiency
# ---------------------------------------------------------------------------

class TestMemoryEfficiency:
    def test_generator_smaller_than_list(self) -> None:
        mem = compare_memory()
        assert mem["generator_size_bytes"] < mem["list_size_bytes"]

    def test_generator_size_is_small(self) -> None:
        mem = compare_memory()
        # Generator object should be at most a few hundred bytes regardless of logical size
        assert mem["generator_size_bytes"] <= 200


# ---------------------------------------------------------------------------
# flatten — yield from
# ---------------------------------------------------------------------------

class TestFlatten:
    def test_flat_list_unchanged(self) -> None:
        assert list(flatten([1, 2, 3])) == [1, 2, 3]

    def test_nested_one_level(self) -> None:
        assert list(flatten([1, [2, 3], 4])) == [1, 2, 3, 4]

    def test_deeply_nested(self) -> None:
        assert list(flatten([1, [2, [3, [4]]]])) == [1, 2, 3, 4]

    def test_mixed_nesting(self) -> None:
        result = list(flatten([1, [2, [3, 4], 5], [6, 7]]))
        assert result == [1, 2, 3, 4, 5, 6, 7]

    def test_empty_nested(self) -> None:
        assert list(flatten([[], [], [1]])) == [1]


# ---------------------------------------------------------------------------
# chain_generators — yield from multiple iterables
# ---------------------------------------------------------------------------

class TestChainGenerators:
    def test_chains_two_lists(self) -> None:
        result = list(chain_generators([1, 2], [3, 4]))
        assert result == [1, 2, 3, 4]

    def test_chains_three_lists(self) -> None:
        result = list(chain_generators([1], [2, 3], [4, 5, 6]))
        assert result == [1, 2, 3, 4, 5, 6]


# ---------------------------------------------------------------------------
# running_total — send()
# ---------------------------------------------------------------------------

class TestRunningTotal:
    def test_accumulates_values(self) -> None:
        gen = running_total()
        next(gen)   # prime
        assert gen.send(10.0) == 10.0
        assert gen.send(20.0) == 30.0
        assert gen.send(5.0) == 35.0

    def test_starts_at_zero(self) -> None:
        gen = running_total()
        initial = next(gen)
        assert initial == 0.0


# ---------------------------------------------------------------------------
# itertools showcase
# ---------------------------------------------------------------------------

class TestDemonstrateItertools:
    def setup_method(self) -> None:
        self.data = demonstrate_itertools()

    def test_chain(self) -> None:
        assert self.data["chain"] == [1, 2, 3, 4, 5]

    def test_islice_fibonacci(self) -> None:
        assert self.data["islice_fibonacci"] == [0, 1, 1, 2, 3, 5, 8, 13]

    def test_cycle_length(self) -> None:
        assert len(self.data["cycle_3"]) == 7
        assert self.data["cycle_3"][0] == "a"

    def test_repeat(self) -> None:
        assert self.data["repeat"] == [0, 0, 0, 0]

    def test_product(self) -> None:
        assert (1, "a") in self.data["product"]
        assert len(self.data["product"]) == 4   # 2 * 2

    def test_permutations(self) -> None:
        perms = self.data["permutations"]
        assert ("A", "B") in perms
        assert ("B", "A") in perms
        assert len(perms) == 6   # P(3,2)

    def test_combinations(self) -> None:
        combs = self.data["combinations"]
        assert ("A", "B") in combs
        assert ("B", "A") not in combs   # combinations are unordered
        assert len(combs) == 6   # C(4,2)

    def test_accumulate(self) -> None:
        assert self.data["accumulate"] == [1, 3, 6, 10, 15]

    def test_starmap(self) -> None:
        assert self.data["starmap"] == [3, 7, 11]


# ---------------------------------------------------------------------------
# natural_numbers and take
# ---------------------------------------------------------------------------

class TestNaturalNumbers:
    def test_take_first_5(self) -> None:
        assert take(5, natural_numbers()) == [1, 2, 3, 4, 5]

    def test_take_0(self) -> None:
        assert take(0, natural_numbers()) == []

    def test_generator_is_infinite(self) -> None:
        # Verify we can safely take 1000 elements
        result = take(1000, natural_numbers())
        assert len(result) == 1000
        assert result[-1] == 1000


# ---------------------------------------------------------------------------
# first_even
# ---------------------------------------------------------------------------

class TestFirstEven:
    def test_finds_first_even(self) -> None:
        assert first_even([1, 3, 5, 4, 7]) == 4

    def test_returns_none_if_no_even(self) -> None:
        assert first_even([1, 3, 5, 7]) is None

    def test_empty_list_returns_none(self) -> None:
        assert first_even([]) is None

    def test_first_element_even(self) -> None:
        assert first_even([2, 3, 4]) == 2


# ---------------------------------------------------------------------------
# pipeline_example
# ---------------------------------------------------------------------------

class TestPipelineExample:
    def test_squares_valid_numbers(self) -> None:
        result = pipeline_example(["3", "4"])
        assert result == [9, 16]

    def test_skips_invalid_strings(self) -> None:
        result = pipeline_example(["  3 ", "  bad ", "", " 4 ", "  -2 "])
        # 3^2=9, 4^2=16, (-2)^2=4
        assert 9 in result
        assert 16 in result
        assert 4 in result

    def test_empty_input(self) -> None:
        assert pipeline_example([]) == []


# ---------------------------------------------------------------------------
# read_lines_chunked
# ---------------------------------------------------------------------------

class TestReadLinesChunked:
    def test_chunks_lines(self) -> None:
        text = "a\nb\nc\nd\ne"
        chunks = list(read_lines_chunked(text, chunk_size=2))
        assert chunks[0] == ["a", "b"]
        assert chunks[1] == ["c", "d"]
        assert chunks[2] == ["e"]

    def test_default_chunk_size(self) -> None:
        text = "\n".join(str(i) for i in range(9))
        chunks = list(read_lines_chunked(text))   # chunk_size=3
        assert len(chunks) == 3
        assert len(chunks[0]) == 3


# ---------------------------------------------------------------------------
# Exercise 1: range_gen
# ---------------------------------------------------------------------------

class TestExercise1RangeGen:
    def test_raises_not_implemented(self) -> None:
        with pytest.raises(NotImplementedError):
            list(exercise_1_range_gen(0, 5))

    @pytest.mark.skip(reason="implement exercise first")
    def test_basic_range(self) -> None:
        assert list(exercise_1_range_gen(0, 5)) == [0, 1, 2, 3, 4]

    @pytest.mark.skip(reason="implement exercise first")
    def test_with_step(self) -> None:
        assert list(exercise_1_range_gen(0, 10, 2)) == [0, 2, 4, 6, 8]

    @pytest.mark.skip(reason="implement exercise first")
    def test_negative_step(self) -> None:
        assert list(exercise_1_range_gen(5, 0, -1)) == [5, 4, 3, 2, 1]

    @pytest.mark.skip(reason="implement exercise first")
    def test_empty_when_start_equals_stop(self) -> None:
        assert list(exercise_1_range_gen(0, 0)) == []

    @pytest.mark.skip(reason="implement exercise first")
    def test_single_element(self) -> None:
        assert list(exercise_1_range_gen(3, 4)) == [3]

    @pytest.mark.skip(reason="implement exercise first")
    def test_returns_generator(self) -> None:
        import types
        result = exercise_1_range_gen(0, 5)
        assert isinstance(result, types.GeneratorType)


# ---------------------------------------------------------------------------
# Exercise 2: running_average
# ---------------------------------------------------------------------------

class TestExercise2RunningAverage:
    def test_raises_not_implemented(self) -> None:
        # The exercise stub raises NotImplementedError either immediately
        # (if it's a plain function) or after priming (if it's a generator).
        # We accept either form here.
        try:
            gen = exercise_2_running_average()
            next(gen)   # prime — needed if the function is a real generator
            with pytest.raises(NotImplementedError):
                gen.send(10.0)
        except NotImplementedError:
            pass   # raised before first yield — also acceptable for a stub

    @pytest.mark.skip(reason="implement exercise first")
    def test_single_value(self) -> None:
        gen = exercise_2_running_average()
        next(gen)
        assert gen.send(10.0) == 10.0

    @pytest.mark.skip(reason="implement exercise first")
    def test_two_values_average(self) -> None:
        gen = exercise_2_running_average()
        next(gen)
        gen.send(10.0)
        assert gen.send(20.0) == 15.0

    @pytest.mark.skip(reason="implement exercise first")
    def test_running_average_sequence(self) -> None:
        gen = exercise_2_running_average()
        next(gen)
        results = [gen.send(v) for v in [10.0, 20.0, 30.0]]
        assert results[0] == 10.0
        assert results[1] == 15.0
        assert results[2] == 20.0

    @pytest.mark.skip(reason="implement exercise first")
    def test_float_precision(self) -> None:
        gen = exercise_2_running_average()
        next(gen)
        gen.send(1.0)
        gen.send(2.0)
        result = gen.send(3.0)
        assert abs(result - 2.0) < 0.0001
