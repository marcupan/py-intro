"""
Chapter 15: Functional Patterns
================================
Python has first-class functions and a rich standard library (functools, itertools,
operator) for functional-style programming.

Key JS -> Python differences:
  - map() and filter() return ITERATORS in Python, not arrays -- wrap in list() if needed
  - reduce() is in functools, not built-in (unlike Array.reduce in JS)
  - partial() ~= Function.prototype.bind for argument pre-filling
  - Python does NOT have first-class currying -- manual patterns required
  - Prefer list/dict/set comprehensions over map/filter in idiomatic Python code
"""

from __future__ import annotations

import operator
import time
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from functools import partial, reduce, wraps
from itertools import (
    batched,  # 3.12+ -- split iterable into fixed-size chunks
    chain,
    dropwhile,
    islice,
    pairwise,  # 3.10+ -- overlapping pairs
    takewhile,
    zip_longest,
)
from typing import NamedTuple, TypeVar, Any

T = TypeVar("T")
A = TypeVar("A")
B = TypeVar("B")


# ---------------------------------------------------------------------------
# 1. map() and filter() -- lazy iterators
# ---------------------------------------------------------------------------
# JS: [1,2,3].map(x => x * 2) -- returns new Array immediately
# Python: map(lambda x: x*2, [1,2,3]) -- returns a lazy iterator
# Python idiomatic: prefer list comprehensions over map/filter for readability

def demonstrate_map_filter() -> None:
    """Show map/filter as iterators vs list comprehensions."""
    numbers = [1, 2, 3, 4, 5, 6]

    # map() -- lazy iterator; must consume it (list, for loop, sum, etc.)
    doubled_iter = map(lambda x: x * 2, numbers)
    doubled_list = list(doubled_iter)  # [2, 4, 6, 8, 10, 12]
    print("map:", doubled_list)

    # Python idiomatic equivalent -- more readable
    doubled_comp = [x * 2 for x in numbers]
    print("comprehension:", doubled_comp)

    # filter() -- lazy iterator
    evens_iter = filter(lambda x: x % 2 == 0, numbers)
    evens_list = list(evens_iter)  # [2, 4, 6]
    print("filter:", evens_list)

    # Prefer comprehension
    evens_comp = [x for x in numbers if x % 2 == 0]
    print("filtered comprehension:", evens_comp)


# ---------------------------------------------------------------------------
# 2. functools.reduce() -- fold left
# ---------------------------------------------------------------------------
# JS: [1,2,3,4].reduce((acc, x) => acc + x, 0)  -- built-in Array method
# Python: functools.reduce(operator.add, [1,2,3,4], 0)  -- imported from functools

def demonstrate_reduce() -> None:
    """Show reduce() for various fold operations."""
    numbers = [1, 2, 3, 4, 5]

    total = reduce(operator.add, numbers, 0)  # 15
    product = reduce(operator.mul, numbers, 1)  # 120
    print(f"sum via reduce: {total}")
    print(f"product via reduce: {product}")

    # Real use case: flattening list of lists
    nested = [[1, 2], [3, 4], [5, 6]]
    flat = reduce(operator.add, nested, [])
    print(f"flattened: {flat}")  # [1, 2, 3, 4, 5, 6]

    # Building a dict from a list of pairs
    pairs = [("a", 1), ("b", 2), ("c", 3)]
    merged = reduce(lambda acc, kv: {**acc, kv[0]: kv[1]}, pairs, {})
    print(f"dict from pairs: {merged}")


# ---------------------------------------------------------------------------
# 3. functools.partial() -- partial application
# ---------------------------------------------------------------------------
# JS: const addFive = add.bind(null, 5)  -- or  const addFive = (x) => add(5, x)
# Python: add_five = partial(add, 5)    -- fixes the first positional argument

def demonstrate_partial() -> None:
    """Show partial application for reusable specialised functions."""

    def power(base: float, exp: float) -> float:
        return base ** exp

    square = partial(power, exp=2)  # fix exp=2; base is still free
    cube = partial(power, exp=3)

    print(f"square(4) = {square(4)}")  # 16
    print(f"cube(3)   = {cube(3)}")  # 27

    # Common pattern: specialise built-in functions
    double = partial(map, lambda x: x * 2)
    print(list(double([1, 2, 3])))  # [2, 4, 6]


# ---------------------------------------------------------------------------
# 4. functools.wraps() -- preserve metadata in decorators
# ---------------------------------------------------------------------------
# When you wrap a function in a decorator, Python loses the original __name__,
# __doc__, etc. @wraps restores them. Essential for debugging and introspection.

def my_decorator(func: Callable[..., T]) -> Callable[..., T]:
    @wraps(func)  # copies __name__, __doc__, __annotations__ from func
    def wrapper(*args: object, **kwargs: object) -> T:
        # Add cross-cutting behaviour here (logging, timing, retries...)
        return func(*args, **kwargs)

    return wrapper


@my_decorator
def greet(name: str) -> str:
    """Return a greeting string."""
    return f"Hello, {name}"


def demonstrate_wraps() -> None:
    """Show that @wraps preserves function metadata."""
    print(f"name: {greet.__name__}")  # 'greet' (not 'wrapper')
    print(f"doc:  {greet.__doc__}")  # 'Return a greeting string.'


# ---------------------------------------------------------------------------
# 5. operator module -- named function equivalents for operators
# ---------------------------------------------------------------------------
# operator.add is a function for +, more efficient than lambda x, y: x + y.
# operator.itemgetter and attrgetter are used heavily with sorted(), map(), max().

def demonstrate_operator_module() -> None:
    """Show operator module usage for sort keys and reductions."""
    # operator.add / mul instead of lambdas
    print(reduce(operator.add, [1, 2, 3, 4]))  # 10
    print(reduce(operator.mul, [1, 2, 3, 4]))  # 24

    # operator.itemgetter -- extract by key/index (faster than lambda)
    records = [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]
    get_age = operator.itemgetter("age")
    sorted_by_age = sorted(records, key=get_age)
    print("sorted by age:", sorted_by_age)

    # operator.attrgetter -- extract object attribute
    @dataclass
    class Point:
        x: float
        y: float

    points = [Point(3, 1), Point(1, 4), Point(2, 2)]
    sorted_by_x = sorted(points, key=operator.attrgetter("x"))
    print("sorted by x:", sorted_by_x)


# ---------------------------------------------------------------------------
# 6. itertools deep dive
# ---------------------------------------------------------------------------

def demonstrate_itertools() -> None:
    """Show key itertools functions for composing iterators."""
    # chain -- concatenate multiple iterables without creating a new list
    a = [1, 2, 3]
    b = [4, 5, 6]
    chained = list(chain(a, b))
    print("chain:", chained)  # [1,2,3,4,5,6]

    # islice -- lazy slicing of any iterable (useful for generators)
    naturals: Iterator[int] = (x for x in range(100))
    first_five = list(islice(naturals, 5))
    print("islice:", first_five)  # [0,1,2,3,4]

    # takewhile -- take elements while condition is True
    data = [2, 4, 6, 7, 8, 10]
    even_prefix = list(takewhile(lambda x: x % 2 == 0, data))
    print("takewhile:", even_prefix)  # [2,4,6] -- stops at 7

    # dropwhile -- skip elements while condition is True, then yield rest
    after_odd = list(dropwhile(lambda x: x % 2 == 0, data))
    print("dropwhile:", after_odd)  # [7,8,10]

    # zip_longest -- zip with fill value for unequal lengths
    short = [1, 2, 3]
    long_ = ["a", "b", "c", "d", "e"]
    zipped = list(zip_longest(short, long_, fillvalue=None))
    print("zip_longest:", zipped)

    # pairwise (3.10+) -- overlapping consecutive pairs
    seq = [1, 2, 3, 4, 5]
    pairs = list(pairwise(seq))
    print("pairwise:", pairs)  # [(1,2),(2,3),(3,4),(4,5)]

    # batched (3.12+) -- split into non-overlapping chunks
    items = range(10)
    chunks = [list(chunk) for chunk in batched(items, 3)]
    print("batched:", chunks)  # [[0,1,2],[3,4,5],[6,7,8],[9]]


# ---------------------------------------------------------------------------
# 7. Immutability patterns -- frozen dataclass and NamedTuple
# ---------------------------------------------------------------------------
# Python objects are mutable by default. For immutable value objects, use:
# - NamedTuple: tuple subclass, indexed AND named, immutable (cannot reassign fields)
# - frozen dataclass: class-like syntax, immutable after creation, hashable

class Point2D(NamedTuple):
    """Immutable 2D point -- NamedTuple is a tuple, so it is hashable."""
    x: float
    y: float

    def distance_to_origin(self) -> float:
        """Compute Euclidean distance to (0, 0)."""
        return (self.x ** 2 + self.y ** 2) ** 0.5


@dataclass(frozen=True)  # frozen=True makes the dataclass immutable
class Color:
    """Immutable RGB color -- frozen dataclass is hashable."""
    r: int
    g: int
    b: int

    def to_hex(self) -> str:
        """Return CSS hex color string."""
        return f"#{self.r:02x}{self.g:02x}{self.b:02x}"


def demonstrate_immutability() -> None:
    """Show immutable records as dict keys (requires hashability)."""
    p = Point2D(3.0, 4.0)
    print(f"point: {p}, distance: {p.distance_to_origin()}")  # 5.0

    # NamedTuple fields cannot be reassigned
    try:
        p.x = 10.0  # type: ignore[misc]  # AttributeError
    except AttributeError:
        print("NamedTuple is immutable -- cannot assign to field")

    color = Color(255, 128, 0)
    print(f"color: {color.to_hex()}")  # #ff8000

    # Frozen dataclass can be used as a dict key (because it is hashable)
    palette: dict[Color, str] = {color: "orange"}
    print(f"palette: {palette}")


# ---------------------------------------------------------------------------
# 8. Higher-order functions
# ---------------------------------------------------------------------------
# Functions that take functions as arguments or return functions.
# This is idiomatic in Python -- decorators, key= arguments, callbacks.

def apply_twice(f: Callable[[T], T], value: T) -> T:
    """Apply function f to value, then apply f again to the result."""
    return f(f(value))


def make_multiplier(factor: float) -> Callable[[float], float]:
    """Return a new function that multiplies its argument by factor."""

    # Closes over 'factor' -- similar to a closure in JS
    def multiply(x: float) -> float:
        return x * factor

    return multiply


def demonstrate_higher_order() -> None:
    """Show functions taking and returning functions."""
    double = make_multiplier(2.0)
    triple = make_multiplier(3.0)
    print(f"double(5): {double(5)}")  # 10.0
    print(f"apply_twice(double, 3): {apply_twice(double, 3)}")  # 12.0


# ---------------------------------------------------------------------------
# 9. Currying pattern -- manual implementation
# ---------------------------------------------------------------------------
# Python does not curry functions automatically (unlike Haskell / Elm).
# Manual currying is possible via closures or partial().

def curry_binary(f: Callable[[A, B], T]) -> Callable[[A], Callable[[B], T]]:
    """Transform a two-argument function into a chain of single-arg functions."""

    def curried(a: A) -> Callable[[B], T]:
        def inner(b: B) -> T:
            return f(a, b)

        return inner

    return curried


def demonstrate_currying() -> None:
    """Show manual currying and its practical use."""

    def add(a: int, b: int) -> int:
        return a + b

    curried_add = curry_binary(add)
    add_five = curried_add(5)  # returns a function that adds 5 to its argument
    print(f"add_five(3): {add_five(3)}")  # 8
    print(f"add_five(10): {add_five(10)}")  # 15


# ---------------------------------------------------------------------------
# 10. Pipeline pattern
# ---------------------------------------------------------------------------
# A pipeline applies a sequence of transformations left-to-right.
# Python has no pipe operator (|> like F# or Elixir), but functools.reduce works.

def pipe(value: T, *funcs: Callable[[T], T]) -> T:
    """Apply each function in turn to value (left-to-right pipeline)."""
    # reduce(f, [f1, f2, f3], initial) applies: f1(initial), f2(result), f3(result)
    return reduce(lambda acc, f: f(acc), funcs, value)


def demonstrate_pipeline() -> None:
    """Show pipeline composition with reduce."""
    strip = str.strip
    lower = str.lower

    def remove_spaces(s: str) -> str:
        return s.replace(" ", "_")

    result = pipe("  Hello World  ", strip, lower, remove_spaces)
    print(f"pipeline result: '{result}'")  # 'hello_world'


# ---------------------------------------------------------------------------
# 11. sorted() with key -- complex sort criteria
# ---------------------------------------------------------------------------

def demonstrate_sorted_with_key() -> None:
    """Show sorted() with composite key functions."""

    @dataclass
    class Person:
        name: str
        age: int

    people = [
        Person("Charlie", 30),
        Person("Alice", 25),
        Person("Bob", 30),
        Person("Alice", 20),
    ]

    # Sort by (age, name) -- multi-key sort using a tuple key
    sorted_people = sorted(people, key=lambda p: (p.age, p.name))
    for person in sorted_people:
        print(f"  {person.name}, {person.age}")
    # Output order: Alice/20, Alice/25, Bob/30, Charlie/30

    # Reverse sort without negating
    by_age_desc = sorted(people, key=operator.attrgetter("age"), reverse=True)
    print("oldest first:", [p.name for p in by_age_desc])


# ---------------------------------------------------------------------------
# 12. any() and all() -- short-circuit evaluation
# ---------------------------------------------------------------------------
# JS: arr.some(pred), arr.every(pred) -- equivalent
# Python: any(pred(x) for x in arr), all(pred(x) for x in arr)
# They short-circuit: stop as soon as the outcome is determined.

def demonstrate_any_all() -> None:
    """Show any() and all() with generator expressions (lazy)."""
    numbers = [2, 4, 6, 7, 10]

    # any() -- True if at least one element satisfies the predicate
    has_odd = any(x % 2 != 0 for x in numbers)
    print(f"has odd: {has_odd}")  # True

    # all() -- True only if every element satisfies the predicate
    all_positive = all(x > 0 for x in numbers)
    print(f"all positive: {all_positive}")  # True

    # Short-circuit demo -- stop early on large list
    big = range(10_000_000)
    has_zero = any(x == 0 for x in big)  # returns True immediately (first element)
    print(f"has zero: {has_zero}")


# ---------------------------------------------------------------------------
# Exercise 1
# ---------------------------------------------------------------------------
def exercise_1_pipeline(*funcs: Callable[[T], T]) -> Callable[[T], T]:
    """
    Create a pipeline combinator that applies functions left-to-right.

    The returned function takes a single value and passes it through each
    function in the order given.

    Args:
        *funcs: Variable number of single-argument callables.

    Returns:
        A new callable that is the composition of all given functions.

    Example:
        double = lambda x: x * 2
        add_one = lambda x: x + 1
        transform = exercise_1_pipeline(double, add_one)
        transform(3)  # (3 * 2) + 1 = 7
    """

    def pipeline_wrapper(initial_value: T) -> T:
        result = initial_value

        for func in funcs:
            result = func(result)

        return result

    return pipeline_wrapper


# ---------------------------------------------------------------------------
# Exercise 2
# ---------------------------------------------------------------------------
def exercise_2_memoize_with_ttl(ttl_seconds: float) -> Callable[..., Callable[..., object]]:
    """
    Decorator factory that caches function results with a time-to-live.

    Cached results are invalidated after ttl_seconds have elapsed since
    they were stored. Each unique set of arguments has its own cache entry
    and its own TTL timer.

    Args:
        ttl_seconds: Number of seconds before a cached value expires.

    Returns:
        A decorator that wraps a function with TTL-based memoization.

    Usage:
        @exercise_2_memoize_with_ttl(ttl_seconds=1.0)
        def expensive(n: int) -> int:
            return n * n

    Notes:
        - Use time.time() to get the current timestamp.
        - The cache key should be a tuple of the positional arguments.
        - Use @wraps on the inner wrapper to preserve function metadata.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        cache: dict[tuple[Any, ...], tuple[Any, float]] = {}

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            current_time = time.time()

            if args in cache:
                cached_result, cached_time = cache[args]
                if current_time - cached_time < ttl_seconds:
                    return cached_result

            result = func(*args, **kwargs)

            cache[args] = (result, current_time)

            return result

        return wrapper

    return decorator


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=== map / filter ===")
    demonstrate_map_filter()

    print("\n=== reduce ===")
    demonstrate_reduce()

    print("\n=== partial ===")
    demonstrate_partial()

    print("\n=== wraps ===")
    demonstrate_wraps()

    print("\n=== operator ===")
    demonstrate_operator_module()

    print("\n=== itertools ===")
    demonstrate_itertools()

    print("\n=== immutability ===")
    demonstrate_immutability()

    print("\n=== pipeline ===")
    demonstrate_pipeline()

    print("\n=== any / all ===")
    demonstrate_any_all()
