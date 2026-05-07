"""
Chapter 01: Variables and Types
================================
Python fundamentals from a JS/TS developer's perspective.

Key insight: Python is dynamically typed at runtime but supports
type annotations for static analysis tools (mypy, pyright).
This mirrors TypeScript's role in the JS ecosystem — annotations
are hints, not enforced by the interpreter.
"""

from __future__ import annotations

import sys
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

# ---------------------------------------------------------------------------
# 1. Dynamic typing vs TS static typing
# ---------------------------------------------------------------------------
# JS/TS: let x: number = 5;  (TS — compile-time only)
# Python: x = 5              (no annotation needed, but type() works at runtime)

x = 5
print(type(x))  # <class 'int'>
x = "now a string"  # valid — Python does NOT enforce types at runtime
print(type(x))  # <class 'str'>

# With annotations (for mypy / IDE), assignment is still dynamic at runtime
y: int = 42


# y = "oops"  # mypy would flag this, but the interpreter would allow it


# ---------------------------------------------------------------------------
# 2. Type annotations — parameter and return signatures
# ---------------------------------------------------------------------------
# JS/TS: function greet(name: string): string { return `Hello, ${name}`; }
def greet(name: str) -> str:
    """Return a greeting string."""
    return f"Hello, {name}"


def add(a: int, b: int) -> int:
    """Add two integers and return the result."""
    return a + b


# ---------------------------------------------------------------------------
# 3. Immutability — int, str, tuple are immutable; list, dict are mutable
# ---------------------------------------------------------------------------
# JS: strings are immutable, objects/arrays are mutable (similar concept)

immutable_str: str = "hello"
# immutable_str[0] = "H"  # TypeError — strings are immutable in Python too

immutable_tuple: tuple[int, int, int] = (1, 2, 3)
# immutable_tuple[0] = 99  # TypeError — tuples are immutable

mutable_list: list[int] = [1, 2, 3]
mutable_list[0] = 99  # OK — lists are mutable (like JS arrays)
mutable_list.append(4)

mutable_dict: dict[str, int] = {"a": 1}
mutable_dict["b"] = 2  # OK — dicts are mutable (like JS objects)

# Demonstrate identity vs equality
a_list = [1, 2, 3]
b_list = a_list  # same reference (like JS object reference)
b_list.append(4)
print(a_list)  # [1, 2, 3, 4] — mutation visible through a_list

c_list = a_list.copy()  # shallow copy — independent reference
c_list.append(5)
print(a_list)  # still [1, 2, 3, 4]

# ---------------------------------------------------------------------------
# 4. None vs null/undefined
# ---------------------------------------------------------------------------
# JS: null (explicit empty), undefined (unset variable)
# Python: None — single concept for "no value"; there is no undefined

nothing: None = None
optional_value: Optional[str] = None  # str | None (modern syntax)
modern_optional: str | None = None  # Python 3.10+ union syntax

# None is a singleton — use "is" for identity check, not "=="
if nothing is None:
    print("nothing is None")

# JS: if (value == null) catches both null and undefined
# Python: if value is None  — explicit, only catches None


# ---------------------------------------------------------------------------
# 5. String features
# ---------------------------------------------------------------------------
name: str = "World"

# f-strings (Python 3.6+) — like JS template literals `Hello, ${name}`
f_string: str = f"Hello, {name}!"
f_expr: str = f"2 + 2 = {2 + 2}"  # expressions inside {}
f_format: str = f"Pi is approximately {3.14159:.2f}"  # format spec

# Multiline strings — triple quotes (no need for \ line continuation)
multiline: str = """
First line
Second line
Third line
""".strip()

# Raw strings — backslashes are literal (useful for regex, Windows paths)
raw: str = r"C:\Users\name\Documents"  # \n is NOT a newline here
regex_pattern: str = r"\d+\.\d+"  # digits.digits

# Common string methods
sample: str = "  Hello, World!  "
print(sample.strip())  # "Hello, World!"  — like JS .trim()
print(sample.lower())  # "  hello, world!  "
print(sample.upper())  # "  HELLO, WORLD!  "
print("hello".replace("l", "r"))  # "herro"
print("a,b,c".split(","))  # ['a', 'b', 'c']  — like JS .split()
print(", ".join(["a", "b"]))  # "a, b"  — like JS .join()
print("hello".startswith("he"))  # True
print("hello".endswith("lo"))  # True
print("llo" in "hello")  # True  — 'in' operator for substring check

# ---------------------------------------------------------------------------
# 6. Numeric types
# ---------------------------------------------------------------------------
# int — arbitrary precision (no overflow like JS Number)
big_int: int = 2 ** 100  # no overflow — Python ints are unbounded
print(big_int)

# float — 64-bit IEEE 754 (same as JS Number)
pi: float = 3.14159
print(0.1 + 0.2)  # 0.30000000000000004 — same floating-point issue as JS

# complex — built-in complex number support (no JS equivalent)
c: complex = 3 + 4j
print(c.real, c.imag)  # 3.0  4.0

# Decimal — use for money / exact decimal arithmetic (no JS built-in equivalent)
# JS devs often use libraries like decimal.js
price: Decimal = Decimal("19.99")
tax: Decimal = Decimal("0.08")
total: Decimal = (price * (1 + tax)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
print(f"Total: ${total}")  # Total: $21.59

# Integer division and modulo
print(7 // 2)  # 3   — floor division (JS: Math.floor(7/2))
print(7 % 2)  # 1   — modulo (same as JS %)
print(2 ** 10)  # 1024 — exponentiation (JS: 2 ** 10 or Math.pow(2, 10))

# ---------------------------------------------------------------------------
# 7. Boolean — True/False (capitalized!), truthy/falsy
# ---------------------------------------------------------------------------
# JS: true/false (lowercase)
# Python: True/False (capitalized — they are actual class instances)

flag: bool = True
print(type(True))  # <class 'bool'>
print(isinstance(True, int))  # True — bool IS a subclass of int in Python!
print(True + True)  # 2 — surprising but valid

# Falsy values in Python (similar to JS but with key differences)
falsy_values = [False, None, 0, 0.0, "", [], {}, set()]
for val in falsy_values:
    if not val:
        print(f"falsy: {val!r}")

# Key difference from JS:
# JS falsy: false, null, undefined, 0, NaN, ""
# Python falsy: False, None, 0, 0.0, 0j, "", [], {}, set(), b""
# Python: "0" is TRUTHY (non-empty string), unlike... well, it's same in JS too
# Python: [] is falsy; JS: [] is truthy! (important difference)


# ---------------------------------------------------------------------------
# 8. Type casting
# ---------------------------------------------------------------------------
# JS: Number("42"), String(42), Boolean(0)
# Python: int("42"), str(42), bool(0)

parsed_int: int = int("42")  # 42
parsed_float: float = float("3.14")  # 3.14
back_to_str: str = str(42)  # "42"
to_bool: bool = bool(0)  # False
to_bool_truthy: bool = bool("hi")  # True

# int() truncates floats (does NOT round)
print(int(3.9))  # 3   — truncates toward zero (JS: Math.trunc(3.9))
print(int(-3.9))  # -3  — truncates toward zero

# Base conversion
print(int("ff", 16))  # 255 — hex string to int
print(int("1010", 2))  # 10  — binary string to int
print(hex(255))  # "0xff"
print(bin(10))  # "0b1010"

# ---------------------------------------------------------------------------
# 9. Multiple assignment — tuple unpacking
# ---------------------------------------------------------------------------
# JS: const [a, b] = [1, 2]; (destructuring)
# Python: a, b = 1, 2  (tuple unpacking — more natural)

a_val, b_val = 10, 20
print(a_val, b_val)  # 10 20

# Swap without temp variable (Python idiom — JS needs const tmp)
a_val, b_val = b_val, a_val
print(a_val, b_val)  # 20 10

# Extended unpacking with * (similar to JS rest element)
first, *rest = [1, 2, 3, 4, 5]
print(first)  # 1
print(rest)  # [2, 3, 4, 5]

head, *middle, last = [1, 2, 3, 4, 5]
print(head, middle, last)  # 1 [2, 3, 4] 5


# Unpack from function return (returning multiple values as tuple)
def min_max(numbers: list[int]) -> tuple[int, int]:
    """Return the minimum and maximum values of a list."""
    return min(numbers), max(numbers)


lo, hi = min_max([3, 1, 4, 1, 5, 9, 2, 6])
print(lo, hi)  # 1 9

# ---------------------------------------------------------------------------
# 10. Constants convention
# ---------------------------------------------------------------------------
# JS/TS: const PI = 3.14159; (enforced by language)
# Python: PI = 3.14159       (convention only — UPPER_SNAKE_CASE signals "don't mutate")
# Python has NO built-in const keyword — it's purely a naming convention

MAX_RETRIES: int = 3  # type annotation makes intent clear to mypy
DEFAULT_TIMEOUT: float = 30.0
API_BASE_URL: str = "https://api.example.com"

# For true runtime immutability, use Final from typing
from typing import Final

GRAVITY: Final[float] = 9.81  # mypy will flag any reassignment as an error


# GRAVITY = 10.0  # mypy error: Cannot assign to final name "GRAVITY"


# ---------------------------------------------------------------------------
# Exercises
# ---------------------------------------------------------------------------

def exercise_1_safe_int_parse(value: str) -> int:
    """
    Parse a string to an integer.
    Return 0 if parsing fails (invalid string or empty string).

    Examples:
        exercise_1_safe_int_parse("42")   -> 42
        exercise_1_safe_int_parse("-5")   -> -5
        exercise_1_safe_int_parse("abc")  -> 0
        exercise_1_safe_int_parse("")     -> 0
    """
    # TODO: Exercise 1 — implement safe integer parsing
    try:
        return int(value)
    except ValueError:
        return 0


def exercise_2_describe_type(value: object) -> str:
    """
    Return a string description of the value's type and content.
    Format: "<type_name>: <value>"

    Examples:
        exercise_2_describe_type(42)          -> "int: 42"
        exercise_2_describe_type("hello")     -> "str: hello"
        exercise_2_describe_type([1, 2, 3])   -> "list: [1, 2, 3]"
        exercise_2_describe_type(None)        -> "NoneType: None"
    """
    # TODO: Exercise 2 — implement type description
    return f"{type(value).__name__}: {value}"


# ---------------------------------------------------------------------------
# Main demonstration block
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("Chapter 01: Variables and Types")
    print("=" * 60)

    print("\n--- Dynamic typing ---")
    val = 42
    print(f"val = {val}, type = {type(val).__name__}")
    val = "changed"  # type: ignore[assignment]
    print(f"val = {val}, type = {type(val).__name__}")

    print("\n--- Type annotations ---")
    print(greet("Python"))
    print(add(3, 7))

    print("\n--- Immutability ---")
    t: tuple[int, int] = (1, 2)
    print(f"tuple: {t}, id: {id(t)}")
    lst: list[int] = [1, 2]
    lst.append(3)
    print(f"list after append: {lst}")

    print("\n--- None check ---")
    opt: str | None = None
    print(f"opt is None: {opt is None}")

    print("\n--- f-strings ---")
    print(f"greet result: {greet('World')}")
    print(f"formatted float: {3.14159:.4f}")

    print("\n--- Numerics ---")
    print(f"2**100 = {2 ** 100}")
    print(f"7 // 2 = {7 // 2}")
    print(f"Decimal total: {total}")

    print("\n--- Booleans ---")
    print(f"bool([]) = {bool([])}")
    print(f"bool([0]) = {bool([0])}")
    print(f"True + True = {True + True}")

    print("\n--- Unpacking ---")
    x1, *xs = [1, 2, 3, 4]
    print(f"first={x1}, rest={xs}")

    print("\n--- Constants ---")
    print(f"GRAVITY = {GRAVITY}")
    print(f"MAX_RETRIES = {MAX_RETRIES}")

    print("\nRun tests: uv run pytest tests/test_ch01.py")

    print(exercise_1_safe_int_parse("42"))

    print(exercise_2_describe_type(42))
    print(exercise_2_describe_type("hello"))

    sys.exit(0)
