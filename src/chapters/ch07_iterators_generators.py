"""
Chapter 07: Iterators & Generators

This is one of the areas where Python differs most from JavaScript.
JS has Symbol.iterator and async iterators, but Python's generator model
is more deeply integrated into the language.

Key ideas:
  - Iterator protocol: __iter__ + __next__
  - Generators: functions that PAUSE execution with yield (no JS equivalent)
  - Generator expressions: lazy evaluation (JS: no direct equivalent)
  - yield from: delegation to sub-generator
  - send(): two-way communication (coroutine-like)
  - itertools: composable building blocks for iteration
"""

import itertools
import sys
from collections.abc import Generator, Iterable, Iterator


# ---------------------------------------------------------------------------
# 1. Iterator protocol
# ---------------------------------------------------------------------------
# An iterator is any object that implements:
#   __iter__(self) -> returns self (makes it also an iterable)
#   __next__(self) -> returns next value, raises StopIteration when done
#
# In JS: objects with [Symbol.iterator]() method returning {next: () => {value, done}}

class CountUp:
    """Iterator that counts from start to stop (inclusive)."""

    def __init__(self, start: int, stop: int) -> None:
        self._current = start
        self._stop = stop

    def __iter__(self) -> "CountUp":
        # Returning self means this object is both iterable and iterator.
        # For separate iterable+iterator objects, __iter__ would return
        # a new iterator instance.
        return self

    def __next__(self) -> int:
        if self._current > self._stop:
            raise StopIteration  # signals end of iteration to for loops
        value = self._current
        self._current += 1
        return value


def demonstrate_iterator_protocol() -> list[int]:
    """Show explicit use of iterator protocol."""
    counter = CountUp(1, 5)

    # Manual iteration (what `for` does under the hood)
    result = []
    it = iter(counter)  # calls __iter__
    while True:
        try:
            value = next(it)  # calls __next__
            result.append(value)
        except StopIteration:
            break

    return result


# ---------------------------------------------------------------------------
# 2. Generator function
# ---------------------------------------------------------------------------
# A generator function contains `yield`. When called, it returns a generator
# object without executing the body. Each call to next() resumes execution
# until the next yield.
#
# KEY INSIGHT: execution is PAUSED at each yield — local state is preserved.
# This is impossible to replicate with a regular JS function.

def count_up_gen(start: int, stop: int) -> Generator[int, None, None]:
    """Generator version of CountUp — much less code."""
    current = start
    while current <= stop:
        yield current  # pause here, hand value to caller, resume on next()
        current += 1


def fibonacci_gen() -> Generator[int, None, None]:
    """Infinite Fibonacci sequence — only computes as many values as needed."""
    a, b = 0, 1
    while True:  # infinite loop is fine — caller controls when to stop
        yield a
        a, b = b, a + b


# ---------------------------------------------------------------------------
# 3. Generator expressions — lazy vs eager
# ---------------------------------------------------------------------------
# List comprehension: [x*2 for x in range(10)]     → builds a list immediately
# Generator expression: (x*2 for x in range(10))   → lazy, computes on demand

def compare_memory() -> dict[str, int]:
    """Compare memory footprint of list vs generator for same data."""
    n = 100_000

    list_comp = [x * 2 for x in range(n)]  # all in memory at once
    gen_exp = (x * 2 for x in range(n))  # lazy — nothing computed yet

    return {
        "list_size_bytes": sys.getsizeof(list_comp),
        "generator_size_bytes": sys.getsizeof(gen_exp),
    }


# ---------------------------------------------------------------------------
# 4. yield from — delegate to a sub-generator
# ---------------------------------------------------------------------------
# Python 3.3+. Passes yield values from an inner generator to the outer caller.
# Also passes return value and send() calls through.

def flatten(nested: list[object]) -> Generator[object, None, None]:
    """Flatten arbitrarily nested lists using yield from."""
    for item in nested:
        if isinstance(item, list):
            yield from flatten(item)  # delegate recursively
        else:
            yield item


def chain_generators(*iterables: Iterable[int]) -> Generator[int, None, None]:
    """Yield from each iterable in sequence."""
    for it in iterables:
        yield from it  # equivalent to: for item in it: yield item


# ---------------------------------------------------------------------------
# 5. send() — two-way communication with generators
# ---------------------------------------------------------------------------
# send(value) resumes the generator AND sends a value in.
# The value of `yield` expression inside the generator receives what was sent.
# First call must be next() or send(None) to advance to the first yield.

def running_total() -> Generator[float, float, None]:
    """
    Accumulator coroutine.
    send(value) → generator adds value and yields running total.
    """
    total: float = 0.0
    while True:
        received: float = yield total  # yield current total, receive next value
        total += received


# ---------------------------------------------------------------------------
# 6. itertools module
# ---------------------------------------------------------------------------
# Composable building blocks. Prefer these over manual loops — they are
# implemented in C and are significantly faster.

def demonstrate_itertools() -> dict[str, list[object]]:
    """Show practical itertools examples."""
    results: dict[str, list[object]] = {}

    # chain — combine multiple iterables into one sequence
    results["chain"] = list(itertools.chain([1, 2], [3, 4], [5]))

    # islice — take first N items from any iterable (works with infinite!)
    results["islice_fibonacci"] = list(itertools.islice(fibonacci_gen(), 8))

    # cycle — repeat an iterable forever (use with islice!)
    results["cycle_3"] = list(itertools.islice(itertools.cycle(["a", "b", "c"]), 7))

    # repeat — yield same value N times (or forever)
    results["repeat"] = list(itertools.repeat(0, 4))

    # product — cartesian product (nested loops flattened)
    results["product"] = list(itertools.product([1, 2], ["a", "b"]))

    # permutations — all orderings
    results["permutations"] = list(itertools.permutations("ABC", 2))

    # combinations — unique unordered subsets
    results["combinations"] = list(itertools.combinations("ABCD", 2))

    # groupby — consecutive runs with same key (requires sorted input!)
    data = sorted(["cat", "cow", "dog", "duck", "deer"], key=lambda s: s[0])
    results["groupby"] = [
        (key, list(group)) for key, group in itertools.groupby(data, key=lambda s: s[0])
    ]

    # starmap — map with argument unpacking
    results["starmap"] = list(itertools.starmap(lambda a, b: a + b, [(1, 2), (3, 4), (5, 6)]))

    # accumulate — running totals (no extra imports needed)
    results["accumulate"] = list(itertools.accumulate([1, 2, 3, 4, 5]))

    return results


# ---------------------------------------------------------------------------
# 7. Infinite generators — safe usage with islice
# ---------------------------------------------------------------------------

def natural_numbers() -> Generator[int, None, None]:
    """Infinite generator of natural numbers starting from 1."""
    n = 1
    while True:
        yield n
        n += 1


def take(n: int, iterable: Iterable[int]) -> list[int]:
    """Take first n items from any iterable — safe with infinite generators."""
    return list(itertools.islice(iterable, n))


# ---------------------------------------------------------------------------
# 8. next() with default — safe iteration
# ---------------------------------------------------------------------------

def first_even(numbers: Iterable[int]) -> int | None:
    """Return the first even number, or None if none found."""
    return next((n for n in numbers if n % 2 == 0), None)


# ---------------------------------------------------------------------------
# 9. File reader generator — practical example
# ---------------------------------------------------------------------------

def read_lines_chunked(
        text: str, chunk_size: int = 3
) -> Generator[list[str], None, None]:
    """
    Simulate chunked file reading — yields batches of lines.
    In real code, replace text.splitlines() with open(filepath).
    """
    lines = text.splitlines()
    for i in range(0, len(lines), chunk_size):
        yield lines[i: i + chunk_size]


# ---------------------------------------------------------------------------
# 10. Generator pipeline — composable processing
# ---------------------------------------------------------------------------

def pipeline_example(raw_data: list[str]) -> list[int]:
    """
    Demonstrate a pipeline of generators:
    raw strings → stripped → non-empty → parsed to int → squared
    """
    stripped = (line.strip() for line in raw_data)
    non_empty = (line for line in stripped if line)
    parsed = (int(line) for line in non_empty if line.lstrip("-").isdigit())
    squared = (n * n for n in parsed)
    return list(squared)


# ---------------------------------------------------------------------------
# Exercises
# ---------------------------------------------------------------------------

def exercise_1_range_gen(
        start: int, stop: int, step: int = 1
) -> Generator[int, None, None]:
    """
    Implement range() as a generator.
    Do NOT use the built-in range() — implement the logic manually with yield.

    Must support:
    - start inclusive, stop exclusive (like built-in range)
    - positive step: count up
    - negative step: count down

    Examples:
        list(exercise_1_range_gen(0, 5))       -> [0, 1, 2, 3, 4]
        list(exercise_1_range_gen(0, 10, 2))   -> [0, 2, 4, 6, 8]
        list(exercise_1_range_gen(5, 0, -1))   -> [5, 4, 3, 2, 1]
        list(exercise_1_range_gen(0, 0))       -> []
    """

    if step == 0:
        raise ValueError("exercise_1_range_gen() arg 3 must not be zero")

    current = start

    if step > 0:
        while current < stop:
            yield current
            current += step

    elif step < 0:
        while current > stop:
            yield current
            current += step


def exercise_2_running_average() -> Generator[float, float, None]:
    """
    Implement a running average coroutine.

    Usage:
        gen = exercise_2_running_average()
        next(gen)           # prime the generator (required before send())
        gen.send(10.0)      # -> 10.0
        gen.send(20.0)      # -> 15.0
        gen.send(30.0)      # -> 20.0

    The generator receives numbers via send() and yields the running average
    after each received value.
    """

    total = 0.0
    count = 0
    average = 0.0

    while True:
        new_value = yield average

        total += new_value
        count += 1
        average = total / count


# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=== Chapter 07: Iterators & Generators ===\n")

    print("1. Iterator protocol:")
    print(f"   CountUp(1,5): {demonstrate_iterator_protocol()}\n")

    print("2. Generator function:")
    print(f"   count_up_gen(1,5): {list(count_up_gen(1, 5))}")
    print(f"   fibonacci (first 10): {list(itertools.islice(fibonacci_gen(), 10))}\n")

    print("3. Generator vs list memory:")
    mem = compare_memory()
    print(f"   List (100k ints): {mem['list_size_bytes']:,} bytes")
    print(f"   Generator (same): {mem['generator_size_bytes']:,} bytes\n")

    print("4. yield from flatten:")
    nested = [1, [2, [3, 4], 5], [6, 7]]
    print(f"   {nested} → {list(flatten(nested))}\n")

    print("5. send() running_total:")
    gen = running_total()
    next(gen)  # prime the coroutine
    totals = [gen.send(v) for v in [10.0, 20.0, 5.0]]
    print(f"   After sending 10, 20, 5: {totals}\n")

    print("6. itertools.islice with infinite generator:")
    print(f"   First 5 naturals: {take(5, natural_numbers())}\n")

    print("7. first_even:")
    print(f"   [1, 3, 5, 4, 7]: {first_even([1, 3, 5, 4, 7])}")
    print(f"   [1, 3, 5]: {first_even([1, 3, 5])}\n")

    print("8. Pipeline:")
    raw = ["  3 ", "  bad ", "", " 4 ", "  -2 "]
    print(f"   Input: {raw}")
    print(f"   Output (squared): {pipeline_example(raw)}\n")

    # === Test Exercise 1: Custom Range Generator ===
    print("--- Testing exercise_1_range_gen ---")

    print(f"Positive step: {list(exercise_1_range_gen(0, 5))}")
    # Expected: [0, 1, 2, 3, 4]

    print(f"Step by 2:     {list(exercise_1_range_gen(0, 10, 2))}")
    # Expected: [0, 2, 4, 6, 8]

    print(f"Negative step: {list(exercise_1_range_gen(5, 0, -1))}")
    # Expected: [5, 4, 3, 2, 1]

    print(f"Empty range:   {list(exercise_1_range_gen(0, 0))}")
    # Expected: []

    # === Test Exercise 2: Running Average Coroutine ===
    print("\n--- Testing exercise_2_running_average ---")

    avg_gen = exercise_2_running_average()

    # 1. Prime the generator (starts the function and pauses at the first yield)
    next(avg_gen)

    # 2. Send values and get the running average immediately
    print(f"Send 10.0 -> {avg_gen.send(10.0)}")  # Expected: 10.0 (10 / 1)
    print(f"Send 20.0 -> {avg_gen.send(20.0)}")  # Expected: 15.0 (30 / 2)
    print(f"Send 30.0 -> {avg_gen.send(30.0)}")  # Expected: 20.0 (60 / 3)
    print(f"Send 0.0  -> {avg_gen.send(0.0)}")  # Expected: 15.0 (60 / 4)

    print("Done.")
