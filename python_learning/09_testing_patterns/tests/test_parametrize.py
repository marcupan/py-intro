"""Demonstrates @pytest.mark.parametrize patterns."""
import pytest

from testing_patterns.examples import fibonacci


# ---------------------------------------------------------------------------
# Pattern 1: basic parametrize
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "n, expected",
    [
        (0, 0),
        (1, 1),
        (2, 1),
        (3, 2),
        (4, 3),
        (5, 5),
        (6, 8),
        (10, 55),
    ],
    ids=[
        "fib(0)=0",
        "fib(1)=1",
        "fib(2)=1",
        "fib(3)=2",
        "fib(4)=3",
        "fib(5)=5",
        "fib(6)=8",
        "fib(10)=55",
    ],
)
def test_fibonacci(n: int, expected: int) -> None:
    """Parametrize over known Fibonacci values with explicit test IDs."""
    assert fibonacci(n) == expected


# ---------------------------------------------------------------------------
# Pattern 2: multiple parameter sets for email validation
# ---------------------------------------------------------------------------


def is_valid_email(email: str) -> bool:
    """Minimal email check — used to demonstrate parametrize with valid/invalid."""
    return bool(email) and "@" in email and "." in email.split("@")[-1]


@pytest.mark.parametrize(
    "email, valid",
    [
        ("user@example.com", True),
        ("name.last@sub.domain.org", True),
        ("", False),
        ("no-at-sign", False),
        ("missing@tld", False),
        ("@nodomain.com", False),
    ],
)
def test_email_validation(email: str, valid: bool) -> None:
    assert is_valid_email(email) is valid


# ---------------------------------------------------------------------------
# Pattern 3: parametrize testing edge cases of a pure function
# ---------------------------------------------------------------------------


def clamp(value: float, lo: float, hi: float) -> float:
    """Clamp value to [lo, hi]."""
    return max(lo, min(hi, value))


@pytest.mark.parametrize(
    "value, lo, hi, expected",
    [
        (5.0, 0.0, 10.0, 5.0),   # within range → unchanged
        (-1.0, 0.0, 10.0, 0.0),  # below min → clamped to lo
        (11.0, 0.0, 10.0, 10.0), # above max → clamped to hi
        (0.0, 0.0, 10.0, 0.0),   # at boundary lo
        (10.0, 0.0, 10.0, 10.0), # at boundary hi
    ],
)
def test_clamp(value: float, lo: float, hi: float, expected: float) -> None:
    assert clamp(value, lo, hi) == pytest.approx(expected)


# ---------------------------------------------------------------------------
# Pattern 4: parametrize with pytest.raises for exception cases
# ---------------------------------------------------------------------------


def safe_divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return a / b


@pytest.mark.parametrize("a, b, expected", [(10.0, 2.0, 5.0), (9.0, 3.0, 3.0)])
def test_safe_divide_ok(a: float, b: float, expected: float) -> None:
    assert safe_divide(a, b) == pytest.approx(expected)


@pytest.mark.parametrize("a", [1.0, -5.0, 0.0])
def test_safe_divide_by_zero_raises(a: float) -> None:
    with pytest.raises(ZeroDivisionError, match="Cannot divide by zero"):
        safe_divide(a, 0.0)
