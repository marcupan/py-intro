"""
Chapter 02: Functions and Control Flow
========================================
Covers Python-specific control structures that have no JS equivalent
(match/case, for/else) plus Python idioms for existing patterns.
"""

from __future__ import annotations

import sys
from typing import Any


# ---------------------------------------------------------------------------
# 1. Function definitions — def, return, default args, *args, **kwargs
# ---------------------------------------------------------------------------
# JS: function add(a, b = 0) { return a + b; }
# Python: def add(a: int, b: int = 0) -> int:

def add(a: int, b: int = 0) -> int:
    """Add two numbers; b defaults to 0."""
    return a + b


def repeat(text: str, times: int = 1, *, separator: str = "") -> str:
    """
    Repeat text N times with an optional separator.

    Note: 'separator' is keyword-only (after bare *).
    In JS there is no keyword-only argument syntax.
    """
    return separator.join([text] * times)


# *args — variable positional arguments (like JS ...rest)
def total(*numbers: int) -> int:
    """Sum any number of integer arguments."""
    return sum(numbers)


# **kwargs — variable keyword arguments (no direct JS equivalent)
def build_config(**kwargs: Any) -> dict[str, Any]:
    """Collect keyword arguments into a dict."""
    return dict(kwargs)


# Combining all parameter kinds in one function
def complex_func(
        required: str,  # positional or keyword, required
        optional: int = 10,  # positional or keyword, with default
        *args: str,  # extra positional  → tuple
        flag: bool = False,  # keyword-only (after *args)
        **kwargs: Any,  # extra keyword     → dict
) -> dict[str, Any]:
    """Demonstrate all Python parameter types."""
    return {
        "required": required,
        "optional": optional,
        "args": args,
        "flag": flag,
        "kwargs": kwargs,
    }


# ---------------------------------------------------------------------------
# 2. Type hints — already shown above; returning Union / tuple
# ---------------------------------------------------------------------------
# Python 3.10+ union syntax: int | str  (previously typing.Union[int, str])

def parse_number(value: str) -> int | float | None:
    """
    Try to parse value as int, then float, else return None.
    Return type is a union — like TS: number | null
    """
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# 3. match statement (Python 3.10+) — structural pattern matching
# ---------------------------------------------------------------------------
# JS has switch/case but NOT structural pattern matching.
# Python's match is closer to Rust's match or Haskell's case expressions.

def classify_http_status(status: int) -> str:
    """Classify an HTTP status code using match/case."""
    match status:
        case 200:
            return "OK"
        case 201:
            return "Created"
        case 301 | 302:  # OR pattern — no JS equivalent in switch
            return "Redirect"
        case code if 400 <= code < 500:  # guard clause
            return f"Client error {code}"
        case code if 500 <= code < 600:
            return f"Server error {code}"
        case _:  # default — like JS default:
            return "Unknown"


def describe_shape(shape: dict[str, Any]) -> str:
    """Match on dict structure — JS switch cannot do this."""
    match shape:
        case {"type": "circle", "radius": r}:
            return f"Circle with radius {r}"
        case {"type": "rectangle", "width": w, "height": h}:
            return f"Rectangle {w}x{h}"
        case {"type": str(unknown_type)}:
            return f"Unknown shape type: {unknown_type}"
        case _:
            return "Not a shape"


def classify_value(value: object) -> str:
    """Match on type — like TS type narrowing but at runtime."""
    match value:
        case int(n) if n < 0:
            return f"negative int: {n}"
        case int(n):
            return f"positive int: {n}"
        case str(s) if len(s) == 0:
            return "empty string"
        case str(s):
            return f"string of length {len(s)}"
        case []:
            return "empty list"
        case [first, *_]:
            return f"list starting with {first}"
        case None:
            return "None"
        case _:
            return f"other: {type(value).__name__}"


# ---------------------------------------------------------------------------
# 4. Walrus operator := (Python 3.8+)
# ---------------------------------------------------------------------------
# "Assignment expression" — assign and return in one expression.
# JS has no direct equivalent (closest: comma operator in for loops).

def find_long_words(words: list[str], min_length: int = 5) -> list[str]:
    """
    Use walrus to compute len once and use it in the condition.
    Without walrus: [w for w in words if len(w) >= min_length]
    With walrus: assigns n inside the condition, reuses in result.
    """
    # n := len(w)  assigns n and evaluates to len(w)
    return [w for w in words if (n := len(w)) >= min_length and n > 0]


def process_input_stream(data: list[str]) -> list[str]:
    """
    Walrus in while loop — read-and-check pattern.
    Common use: reading chunks until empty.
    """
    results: list[str] = []
    index = 0
    # Walrus avoids repeating the indexing expression
    while index < len(data) and (line := data[index].strip()):
        results.append(line.upper())
        index += 1
    return results


# ---------------------------------------------------------------------------
# 5. Ternary expression
# ---------------------------------------------------------------------------
# JS:     condition ? valueIfTrue : valueIfFalse
# Python: valueIfTrue if condition else valueIfFalse  (reversed order!)

def clamp(value: int, lo: int, hi: int) -> int:
    """Clamp value to [lo, hi] using nested ternary."""
    # Python ternary reads more naturally but order is different from JS
    return lo if value < lo else hi if value > hi else value


def label_sign(n: int) -> str:
    """Label a number's sign using ternary."""
    return "positive" if n > 0 else "negative" if n < 0 else "zero"


# ---------------------------------------------------------------------------
# 6. List comprehensions — [expr for item in iterable if condition]
# ---------------------------------------------------------------------------
# JS: array.map(fn).filter(fn)  — requires chaining two methods
# Python: single expression, often more readable

squares_of_evens: list[int] = [x ** 2 for x in range(10) if x % 2 == 0]
# JS equivalent: Array.from({length:10},(_,i)=>i).filter(x=>x%2===0).map(x=>x**2)

# Dict comprehension — JS has no syntax equivalent (use Object.fromEntries)
word_lengths: dict[str, int] = {w: len(w) for w in ["cat", "elephant", "dog"]}

# Set comprehension — unique values from expression
unique_remainders: set[int] = {x % 5 for x in range(20)}

# Generator expression — lazy evaluation (memory efficient for large data)
# Wrap in () instead of []
gen_sum: int = sum(x ** 2 for x in range(1000))  # no intermediate list created

# Nested list comprehension — flatten or build matrix
matrix: list[list[int]] = [[i * j for j in range(1, 4)] for i in range(1, 4)]
flat: list[int] = [cell for row in matrix for cell in row]

# ---------------------------------------------------------------------------
# 7. Lambda — anonymous functions
# ---------------------------------------------------------------------------
# JS: (x) => x * 2      (can be multiline)
# Python: lambda x: x*2  (single expression ONLY — Python lambdas are limited)

double = lambda x: x * 2  # noqa: E731 — fine for learning; prefer def in prod
print(double(5))  # 10

# Common use: as key function for sorting
words_sample = ["banana", "apple", "cherry", "date"]
sorted_by_length = sorted(words_sample, key=lambda w: len(w))
sorted_by_last = sorted(words_sample, key=lambda w: w[-1])


# For complex logic, prefer a named function over lambda
def sort_key(word: str) -> tuple[int, str]:
    """Sort by length first, then alphabetically."""
    return (len(word), word)


sorted_complex = sorted(words_sample, key=sort_key)


# ---------------------------------------------------------------------------
# 8. for/else and while/else — NO JS equivalent
# ---------------------------------------------------------------------------
# The else block runs ONLY if the loop completed without hitting break.
# This is unique to Python — use it to signal "item not found" cleanly.

def find_prime_factor(n: int) -> int | None:
    """
    Return the first prime factor of n, or None if n is prime.
    for/else is cleaner than a 'found' flag variable.
    """
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return i  # break would also work; return exits the function
    else:
        # This runs only if for loop finished without break/return
        return None  # n has no factors → n is prime


def search_item(items: list[str], target: str) -> str:
    """Demonstrate for/else as a search pattern."""
    for item in items:
        if item == target:
            break  # found — else block will NOT run
    else:
        return f"'{target}' not found"  # loop exhausted without break
    return f"Found: {target}"


# ---------------------------------------------------------------------------
# 9. pass, continue, break
# ---------------------------------------------------------------------------
# pass — no-op placeholder (JS has no equivalent; JS uses empty {})
class _Placeholder:
    pass  # valid empty class body


def _todo_function() -> None:
    pass  # placeholder for not-yet-implemented function


def skip_negatives(numbers: list[int]) -> list[int]:
    """Use continue to skip unwanted values (same semantics as JS continue)."""
    result: list[int] = []
    for n in numbers:
        if n < 0:
            continue  # skip to next iteration
        result.append(n)
    return result


def find_first_even(numbers: list[int]) -> int | None:
    """Use break to stop early (same semantics as JS break)."""
    for n in numbers:
        if n % 2 == 0:
            return n  # early exit; break would also work here
    return None


# ---------------------------------------------------------------------------
# 10. Unpacking in for — enumerate, zip, items
# ---------------------------------------------------------------------------
# JS: array.entries() for index+value; Python: enumerate()
fruits = ["apple", "banana", "cherry"]

for i, fruit in enumerate(fruits):
    print(f"{i}: {fruit}")

# enumerate with start offset
for i, fruit in enumerate(fruits, start=1):
    print(f"{i}. {fruit}")

# zip — iterate two sequences in lockstep (JS: no built-in, use index)
names = ["Alice", "Bob", "Charlie"]
scores = [95, 87, 92]
for name, score in zip(names, scores):
    print(f"{name}: {score}")

# dict.items() — unpack key-value pairs
config: dict[str, int] = {"timeout": 30, "retries": 3, "port": 8080}
for key, value in config.items():
    print(f"{key} = {value}")


# ---------------------------------------------------------------------------
# Exercises
# ---------------------------------------------------------------------------

def exercise_1_fizzbuzz(n: int) -> list[str]:
    """
    Return FizzBuzz list for range 1..n (inclusive).

    Rules:
        - Multiple of 15 → "FizzBuzz"
        - Multiple of 3  → "Fizz"
        - Multiple of 5  → "Buzz"
        - Otherwise      → str(number)

    REQUIREMENT: use the match statement (not if/elif chain).

    Examples:
        exercise_1_fizzbuzz(5) -> ["1", "2", "Fizz", "4", "Buzz"]
        exercise_1_fizzbuzz(15)[-1] -> "FizzBuzz"
    """
    # TODO: Exercise 1 — implement FizzBuzz using match statement

    result = []

    for i in range(1, n + 1):
        match (i % 3, i % 5):
            case (0, 0):
                result.append("FizzBuzz")
            case (0, _):
                result.append("Fizz")
            case (_, 0):
                result.append("Buzz")
            case _:
                result.append(str(i))

    return result


def exercise_2_flatten(nested: list[list[int]]) -> list[int]:
    """
    Flatten one level of nesting using a list comprehension.

    Examples:
        exercise_2_flatten([[1, 2], [3, 4]]) -> [1, 2, 3, 4]
        exercise_2_flatten([])               -> []
        exercise_2_flatten([[1], [], [2]])   -> [1, 2]
    """
    # TODO: Exercise 2 — implement flatten using a list comprehension

    raise [item for sublist in nested for item in sublist]


# ---------------------------------------------------------------------------
# Main demonstration block
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("Chapter 02: Functions and Control Flow")
    print("=" * 60)

    print("\n--- Function defaults and *args/**kwargs ---")
    print(add(3))
    print(add(3, 7))
    print(repeat("hi", 3, separator="-"))
    print(total(1, 2, 3, 4))
    print(build_config(host="localhost", port=8080))

    print("\n--- match statement ---")
    for code in [200, 201, 301, 404, 500, 999]:
        print(f"  {code} → {classify_http_status(code)}")

    print("\n--- describe_shape ---")
    print(describe_shape({"type": "circle", "radius": 5}))
    print(describe_shape({"type": "rectangle", "width": 4, "height": 6}))

    print("\n--- classify_value ---")
    for v in [-3, 42, "", "hello", [], [1, 2], None]:
        print(f"  {v!r} → {classify_value(v)}")

    print("\n--- walrus operator ---")
    long_words = find_long_words(["cat", "elephant", "dog", "python"])
    print(f"Long words: {long_words}")

    print("\n--- ternary ---")
    for num in [-5, 0, 7]:
        print(f"  {num} is {label_sign(num)}")

    print("\n--- list comprehensions ---")
    print(f"squares_of_evens: {squares_of_evens}")
    print(f"word_lengths: {word_lengths}")

    print("\n--- for/else ---")
    print(find_prime_factor(49))  # 7
    print(find_prime_factor(17))  # None (17 is prime)
    print(search_item(["a", "b", "c"], "b"))
    print(search_item(["a", "b", "c"], "z"))

    print("\n--- enumerate and zip ---")
    for i, f in enumerate(["apple", "banana"], start=1):
        print(f"  {i}. {f}")

    print("\nRun tests: uv run pytest tests/test_ch02.py")

    sys.exit(0)
