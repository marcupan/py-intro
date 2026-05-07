"""
Chapter 05: Error Handling

Python error handling goes significantly beyond JS try/catch.
Key differences:
  - try/else block (no JS equivalent)
  - Exception hierarchy (not just Error)
  - raise ... from ... for chained exceptions
  - ExceptionGroup for Python 3.11+
  - warnings module for non-fatal issues
"""

import contextlib
import warnings
from typing import Any


# ---------------------------------------------------------------------------
# 1. try / except / else / finally
# ---------------------------------------------------------------------------
# JS:  try { ... } catch(e) { ... } finally { ... }
# Python adds `else` which runs ONLY if NO exception was raised.
# This is a Python-specific construct with no JS equivalent.

def demonstrate_try_else_finally() -> str:
    """Show all four clauses of a try block."""
    result = []
    try:
        value = int("42")  # succeeds — no exception raised
        result.append(f"parsed: {value}")
    except ValueError:
        result.append("caught ValueError")
    else:
        # Runs only when the try block succeeded — JS has no equivalent
        result.append("else: no exception occurred")
    finally:
        # Always runs — same role as JS finally
        result.append("finally: always executes")
    return ", ".join(result)


# ---------------------------------------------------------------------------
# 2. except ExceptionType as e — catching specific types
# ---------------------------------------------------------------------------
# JS:  catch(e) { if (e instanceof TypeError) ... }
# Python: separate except clauses per type — cleaner and exhaustive

def safe_parse(value: object) -> int:
    """Demonstrate multiple except clauses."""
    try:
        return int(value)  # type: ignore[arg-type]
    except TypeError:
        # value is not a type that int() accepts at all
        raise
    except ValueError:
        # value is a string but not numeric — recoverable
        return 0


# ---------------------------------------------------------------------------
# 3. Exception hierarchy
# ---------------------------------------------------------------------------
# BaseException
#   ├── SystemExit, KeyboardInterrupt, GeneratorExit  (rarely caught)
#   └── Exception          ← catch-all for application code
#         ├── ValueError   ← wrong value for a valid type
#         ├── TypeError    ← wrong type entirely
#         ├── KeyError     ← missing dict key
#         ├── IndexError   ← list index out of range
#         ├── AttributeError ← missing object attribute
#         ├── FileNotFoundError (subclass of OSError)
#         └── RuntimeError ← general runtime problem

def show_hierarchy() -> dict[str, bool]:
    """Demonstrate that subclasses are caught by parent handlers."""
    results: dict[str, bool] = {}

    # FileNotFoundError IS-A OSError IS-A Exception
    try:
        raise FileNotFoundError("demo")
    except OSError:
        results["FileNotFoundError caught by OSError"] = True

    # ValueError IS-A Exception
    try:
        raise ValueError("bad value")
    except Exception:
        results["ValueError caught by Exception"] = True

    return results


# ---------------------------------------------------------------------------
# 4. raise and raise ... from ... — chained exceptions
# ---------------------------------------------------------------------------
# JS has no direct equivalent for chained exceptions.
# Python's __cause__ (explicit) and __context__ (implicit) preserve the chain.

class DatabaseError(RuntimeError):
    """Raised when a database operation fails."""


def fetch_user(user_id: int) -> dict[str, object]:
    """Demonstrate raise ... from ... for chained exceptions."""
    try:
        # Simulate a low-level failure
        if user_id <= 0:
            raise ValueError(f"Invalid user_id: {user_id}")
        return {"id": user_id, "name": "Alice"}
    except ValueError as original:
        # Wrap in domain-level error; original is set as __cause__
        raise DatabaseError("User lookup failed") from original


# Bare `raise` re-raises the current exception WITHOUT resetting traceback.
# `raise e` re-raises but resets the traceback to the current line.
def reraise_correctly(data: list[int]) -> int:
    """Show the difference between bare raise and raise e."""
    try:
        return data[0]
    except IndexError:
        # Bare raise preserves original traceback location
        raise


# ---------------------------------------------------------------------------
# 5. Custom exception classes
# ---------------------------------------------------------------------------

class AppError(ValueError):
    """Base application error with an HTTP-style status code."""

    def __init__(self, message: str, code: int = 400) -> None:
        super().__init__(message)
        self.code = code
        self.message = message

    def __str__(self) -> str:
        return f"[{self.code}] {self.message}"


class NotFoundError(AppError):
    """Resource not found — maps to HTTP 404."""

    def __init__(self, resource: str) -> None:
        super().__init__(f"{resource} not found", code=404)


class ValidationError(AppError):
    """Invalid input — maps to HTTP 422."""

    def __init__(self, field: str, reason: str) -> None:
        super().__init__(f"Field '{field}': {reason}", code=422)
        self.field = field


# ---------------------------------------------------------------------------
# 6. Exception groups (Python 3.11+)
# ---------------------------------------------------------------------------
# Allows raising and handling multiple concurrent exceptions — useful in
# async code where several tasks may fail simultaneously.
# JS has no equivalent; closest would be Promise.allSettled inspection.

def demonstrate_exception_group() -> list[str]:
    """Show ExceptionGroup and except* syntax."""
    caught: list[str] = []

    try:
        # Simulate multiple concurrent failures
        raise ExceptionGroup(
            "multiple errors",
            [
                ValueError("bad value"),
                TypeError("wrong type"),
                KeyError("missing key"),
            ],
        )
    except* ValueError as eg:
        # except* matches only ValueError instances from the group
        caught.extend(f"ValueError: {e}" for e in eg.exceptions)
    except* (TypeError, KeyError) as eg:
        caught.extend(f"{type(e).__name__}: {e}" for e in eg.exceptions)

    return caught


# ---------------------------------------------------------------------------
# 7. contextlib.suppress — silently ignore specific exceptions
# ---------------------------------------------------------------------------
# Equivalent pattern in JS: try { ... } catch(e) { if (!(e instanceof X)) throw e }
# Python makes this declarative and readable.

def safe_delete(data: dict[str, object], key: str) -> None:
    """Delete a key without raising if it does not exist."""
    with contextlib.suppress(KeyError):
        del data[key]


# ---------------------------------------------------------------------------
# 8. Re-raising: bare raise vs raise e
# ---------------------------------------------------------------------------
# bare `raise`  → re-raises the active exception, traceback points to origin
# `raise e`     → re-raises, but traceback is reset to this line (loses origin)
# Rule: always prefer bare raise when you want to preserve the stack trace.

def example_bare_raise(items: list[int]) -> int:
    try:
        return items[-1]
    except IndexError:
        # Preserves original traceback — prefer this form
        raise


# ---------------------------------------------------------------------------
# 9. assert statements
# ---------------------------------------------------------------------------
# Used for invariants that should never be violated in correct code.
# IMPORTANT: asserts are disabled when Python runs with the -O flag.
# Never use assert for input validation of user / external data.

def process_positive(n: int) -> int:
    """Process a number that must be positive — assert as internal invariant."""
    assert n > 0, f"Expected positive integer, got {n}"
    return n * 2


# ---------------------------------------------------------------------------
# 10. warnings module
# ---------------------------------------------------------------------------
# Warnings are non-fatal notices — for deprecation, future API changes, etc.
# JS equivalent: console.warn(), but Python's system integrates with logging.

def legacy_function(value: int) -> int:
    """Deprecated function — emit a DeprecationWarning."""
    warnings.warn(
        "legacy_function is deprecated; use process_positive() instead",
        DeprecationWarning,
        stacklevel=2,  # points warning to the caller, not here
    )
    return value


# ---------------------------------------------------------------------------
# Exercises
# ---------------------------------------------------------------------------

def exercise_1_safe_divide(a: float, b: float) -> float | None:
    """
    Divide a by b and return the result.
    Return None if b is zero (division by zero).

    Examples:
        exercise_1_safe_divide(10, 2)  -> 5.0
        exercise_1_safe_divide(5, 0)   -> None
    """

    try:
        return a / b
    except ZeroDivisionError:
        return None


def exercise_2_parse_config(data: dict[str, str]) -> dict[str, int]:
    """
    Convert a dict of string values to integers.
    Raise ValueError(f"Invalid value for field '{key}'") for any
    value that cannot be parsed as an integer.

    Examples:
        exercise_2_parse_config({"port": "8080", "timeout": "30"})
            -> {"port": 8080, "timeout": 30}
        exercise_2_parse_config({"port": "abc"})
            -> raises ValueError("Invalid value for field 'port'")
    """

    parsed_data: dict[str, int] = {}

    for key, value in data.items():
        try:
            parsed_data[key] = int(value)
        except ValueError:
            raise ValueError(f"Invalid value for field '{key}'")

    return parsed_data


# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=== Chapter 05: Error Handling ===\n")

    print("1. try/else/finally:")
    print(f"   {demonstrate_try_else_finally()}\n")

    print("2. Exception hierarchy:")
    for desc, val in show_hierarchy().items():
        print(f"   {desc}: {val}")
    print()

    print("3. Custom exceptions:")
    try:
        raise NotFoundError("User")
    except AppError as e:
        print(f"   Caught AppError: {e} (code={e.code})")
    print()

    print("4. Chained exceptions:")
    try:
        fetch_user(-1)
    except DatabaseError as e:
        print(f"   Caught: {e}")
        print(f"   Caused by: {e.__cause__}")
    print()

    print("5. Exception groups (Python 3.11+):")
    caught = demonstrate_exception_group()
    for item in caught:
        print(f"   {item}")
    print()

    print("6. contextlib.suppress:")
    d: dict[str, object] = {"a": 1}
    safe_delete(d, "missing_key")  # no exception raised
    print(f"   dict after safe_delete of missing key: {d}\n")

    print("7. Warnings:")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        legacy_function(10)
        if w:
            print(f"   Warning: {w[0].message}\n")

    # === Test Exercise 1: Safe Divide ===
    print("--- Testing exercise_1_safe_divide ---")

    # Example 1: Normal division
    result1 = exercise_1_safe_divide(10, 2)
    print(f"10 / 2 = {result1}")  # Expected: 5.0

    # Example 2: Division by zero
    result2 = exercise_1_safe_divide(5, 0)
    print(f"5 / 0 = {result2}")  # Expected: None

    # === Test Exercise 2: Parse Config ===
    print("\n--- Testing exercise_2_parse_config ---")

    # Example 1: Valid config
    valid_config = {"port": "8080", "timeout": "30"}
    parsed_config = exercise_2_parse_config(valid_config)
    print(f"Valid config parsed: {parsed_config}")
    # Expected: {'port': 8080, 'timeout': 30}

    # Example 2: Invalid config (should raise ValueError)
    invalid_config = {"port": "8080", "timeout": "abc"}
    print("Testing invalid config...")
    try:
        exercise_2_parse_config(invalid_config)
        print("Failed: ValueError was not raised!")
    except ValueError as e:
        print(f"Success: Caught expected error -> {e}")
        # Expected: Success: Caught expected error -> Invalid value for field 'timeout'

    print("Done.")
