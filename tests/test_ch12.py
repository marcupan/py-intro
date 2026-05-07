"""
Tests for Chapter 12: Testing with pytest

This file demonstrates pytest patterns:
  - Basic assertions
  - Fixtures (function and module scope)
  - @pytest.mark.parametrize
  - pytest.raises
  - Mocking with unittest.mock
  - Async testing (asyncio_mode = "auto")
"""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock, Mock, call, patch

import pytest

from chapters.ch12_testing import (
    Calculator,
    EmailService,
    UserRegistration,
    add,
    async_double,
    async_fetch_status,
    clamp,
    demonstrate_mock_usage,
    divide,
    is_palindrome,
    multiply,
    parse_positive,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def calculator() -> Calculator:
    """Fresh Calculator for each test — like beforeEach()."""
    return Calculator()


@pytest.fixture
def mock_email_service() -> MagicMock:
    """Pre-configured mock EmailService."""
    mock = MagicMock(spec=EmailService)
    mock.send.return_value = True
    return mock


@pytest.fixture
def registration(mock_email_service: MagicMock) -> UserRegistration:
    """UserRegistration with injected mock email service."""
    return UserRegistration(mock_email_service)


# ---------------------------------------------------------------------------
# Basic assertions
# ---------------------------------------------------------------------------

def test_add_two_positive_numbers() -> None:
    assert add(2, 3) == 5


def test_add_negative_numbers() -> None:
    assert add(-1, -2) == -3


def test_add_zero() -> None:
    assert add(0, 0) == 0
    assert add(5, 0) == 5


def test_palindrome_true() -> None:
    assert is_palindrome("racecar") is True


def test_palindrome_false() -> None:
    assert is_palindrome("hello") is False


def test_palindrome_case_insensitive() -> None:
    assert is_palindrome("Racecar") is True


def test_palindrome_with_spaces() -> None:
    assert is_palindrome("race car") is True


# ---------------------------------------------------------------------------
# @pytest.mark.parametrize — test multiple inputs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("a,b,expected", [
    (2, 3, 5),
    (0, 0, 0),
    (-1, 1, 0),
    (100, -50, 50),
    (-10, -10, -20),
])
def test_add_parametrized(a: int, b: int, expected: int) -> None:
    assert add(a, b) == expected


@pytest.mark.parametrize("a,b,expected", [
    (3, 4, 12),
    (0, 100, 0),
    (-2, 5, -10),
    (7, 7, 49),
])
def test_multiply_parametrized(a: int, b: int, expected: int) -> None:
    assert multiply(a, b) == expected


@pytest.mark.parametrize("value,lo,hi,expected", [
    pytest.param(5.0, 0.0, 10.0, 5.0, id="in-range"),
    pytest.param(-5.0, 0.0, 10.0, 0.0, id="below-min"),
    pytest.param(15.0, 0.0, 10.0, 10.0, id="above-max"),
    pytest.param(0.0, 0.0, 0.0, 0.0, id="equal-bounds"),
])
def test_clamp_parametrized(value: float, lo: float, hi: float, expected: float) -> None:
    assert clamp(value, lo, hi) == expected


@pytest.mark.parametrize("word,expected", [
    ("racecar", True),
    ("madam", True),
    ("hello", False),
    ("python", False),
    ("a", True),  # single character
    ("", True),  # empty string
])
def test_palindrome_parametrized(word: str, expected: bool) -> None:
    assert is_palindrome(word) is expected


# ---------------------------------------------------------------------------
# pytest.raises — exception testing
# ---------------------------------------------------------------------------

def test_divide_raises_on_zero() -> None:
    with pytest.raises(ZeroDivisionError):
        divide(10, 0)


def test_divide_raises_with_message() -> None:
    with pytest.raises(ZeroDivisionError, match="Cannot divide by zero"):
        divide(5, 0)


def test_divide_normal() -> None:
    assert divide(10, 2) == 5.0
    assert divide(7, 2) == 3.5


def test_parse_positive_valid() -> None:
    assert parse_positive("42") == 42
    assert parse_positive("1") == 1


def test_parse_positive_zero_raises() -> None:
    with pytest.raises(ValueError, match="positive"):
        parse_positive("0")


def test_parse_positive_negative_raises() -> None:
    with pytest.raises(ValueError):
        parse_positive("-5")


def test_parse_positive_non_number_raises() -> None:
    with pytest.raises(ValueError):
        parse_positive("abc")


# ---------------------------------------------------------------------------
# Fixtures in tests
# ---------------------------------------------------------------------------

def test_calculator_add_with_fixture(calculator: Calculator) -> None:
    assert calculator.add(2, 3) == 5


def test_calculator_subtract_with_fixture(calculator: Calculator) -> None:
    assert calculator.subtract(10, 4) == 6


def test_calculator_multiply_with_fixture(calculator: Calculator) -> None:
    assert calculator.multiply(3, 7) == 21


def test_calculator_divide_with_fixture(calculator: Calculator) -> None:
    assert calculator.divide(15, 3) == 5.0


def test_calculator_divide_by_zero_with_fixture(calculator: Calculator) -> None:
    with pytest.raises(ZeroDivisionError):
        calculator.divide(1, 0)


# ---------------------------------------------------------------------------
# Mocking
# ---------------------------------------------------------------------------

def test_mock_email_service_called(
        registration: UserRegistration,
        mock_email_service: MagicMock,
) -> None:
    """Verify that register() calls email service."""
    result = registration.register("alice", "alice@example.com")
    assert result["email_sent"] is True
    mock_email_service.send.assert_called_once()


def test_mock_email_called_with_correct_email(
        registration: UserRegistration,
        mock_email_service: MagicMock,
) -> None:
    """Verify the email was sent to the correct address."""
    registration.register("bob", "bob@example.com")
    call_kwargs = mock_email_service.send.call_args
    # Handles both positional and keyword arguments
    called_to = call_kwargs.kwargs.get("to") or call_kwargs.args[0]
    assert called_to == "bob@example.com"


def test_demonstrate_mock_usage_returns_expected_structure() -> None:
    result = demonstrate_mock_usage()
    assert "result" in result
    assert "called_with_email" in result
    assert "alice@example.com" in result["called_with_email"]


def test_patch_context_manager() -> None:
    """patch() replaces the target only within the with block."""
    with patch.object(EmailService, "send", return_value=True) as mock_send:
        service = EmailService()
        result = service.send("x@y.com", "Hi", "Body")
        assert result is True
        assert mock_send.call_count == 1

    # After the block, the original (raises NotImplementedError) is restored
    fresh_service = EmailService()
    with pytest.raises(NotImplementedError):
        fresh_service.send("x@y.com", "Hi", "Body")


def test_mock_side_effect_sequence() -> None:
    """Mock can return different values on successive calls."""
    mock = Mock()
    mock.side_effect = [1, 2, 3]
    assert mock() == 1
    assert mock() == 2
    assert mock() == 3


def test_mock_side_effect_raises_exception() -> None:
    """Mock can raise an exception as side_effect."""
    mock = Mock()
    mock.side_effect = ValueError("connection failed")
    with pytest.raises(ValueError, match="connection failed"):
        mock()


def test_magic_mock_len() -> None:
    """MagicMock supports dunder methods like __len__."""
    magic = MagicMock()
    magic.__len__.return_value = 5
    assert len(magic) == 5


# ---------------------------------------------------------------------------
# Async testing (asyncio_mode = "auto" in pyproject.toml)
# ---------------------------------------------------------------------------

async def test_async_double_basic() -> None:
    result = await async_double(21)
    assert result == 42


async def test_async_double_zero() -> None:
    result = await async_double(0)
    assert result == 0


async def test_async_fetch_status_https() -> None:
    status = await async_fetch_status("https://example.com")
    assert status == 200


async def test_async_fetch_status_http() -> None:
    status = await async_fetch_status("http://example.com")
    assert status == 404


async def test_async_gather_runs_concurrently() -> None:
    """Verify gather runs coroutines concurrently."""
    import time

    async def wait_and_return(n: int) -> int:
        await asyncio.sleep(0.05)
        return n

    start = time.monotonic()
    results = await asyncio.gather(wait_and_return(1), wait_and_return(2), wait_and_return(3))
    elapsed = time.monotonic() - start

    assert list(results) == [1, 2, 3]
    assert elapsed < 0.12, f"Should be concurrent, took {elapsed:.3f}s"


async def test_async_mock_with_async_mock() -> None:
    """AsyncMock for mocking async functions."""
    mock_fetch = AsyncMock(return_value={"user": "alice"})
    result = await mock_fetch("/api/users/1")
    assert result == {"user": "alice"}
    mock_fetch.assert_called_once_with("/api/users/1")


# ---------------------------------------------------------------------------
# Exercise 1 — Calculator tests
# ---------------------------------------------------------------------------

@pytest.fixture
def calc() -> Calculator:
    """Фікстура, яка створює чистий екземпляр Calculator для кожного тесту."""
    return Calculator()


@pytest.mark.parametrize("a, b, expected", [
    (1.0, 1.0, 2.0),
    (-5.0, 10.0, 5.0),
    (0.0, 0.0, 0.0),
    (2.5, 3.5, 6.0)
])
def test_exercise_calculator_add(calc: Calculator, a: float, b: float, expected: float) -> None:
    assert calc.add(a, b) == expected


def test_exercise_calculator_divide_by_zero(calc: Calculator) -> None:
    with pytest.raises(ZeroDivisionError, match="Cannot divide by zero"):
        calc.divide(10.0, 0.0)


def test_exercise_calculator_subtract(calc: Calculator) -> None:
    assert calc.subtract(10.0, 3.0) == 7.0
    assert calc.subtract(-5.0, -2.0) == -3.0


def test_exercise_calculator_multiply(calc: Calculator) -> None:
    assert calc.multiply(4.0, 5.0) == 20.0
    assert calc.multiply(-2.0, 3.0) == -6.0
    assert calc.multiply(10.0, 0.0) == 0.0


def test_exercise_calculator_chained_operations(calc: Calculator) -> None:
    step1 = calc.add(10.0, 2.0)  # 10 + 2 = 12.0
    step2 = calc.divide(step1, 3.0)  # 12 / 3 = 4.0
    step3 = calc.multiply(step2, 5.0)  # 4 * 5 = 20.0
    step4 = calc.subtract(step3, 7.0)  # 20 - 7 = 13.0

    assert step4 == 13.0
