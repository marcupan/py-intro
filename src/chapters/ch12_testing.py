"""
Chapter 12: Testing with pytest
================================
Python testing patterns from a JS/TS developer's perspective.

Key differences from Jest/Vitest:
  - No describe blocks by default (use classes for grouping)
  - Fixtures replace beforeEach/afterEach/beforeAll/afterAll
  - @pytest.mark.parametrize replaces describe/it.each
  - Assertions use plain `assert` (no expect().toBe())
  - pytest rewrites `assert` for rich failure output

  Jest/Vitest   ≈   pytest
  describe()    ≈   Test class (optional)
  it() / test() ≈   def test_*()
  beforeEach()  ≈   @pytest.fixture (function scope)
  afterEach()   ≈   fixture with yield
  expect(x).toBe(y) ≈  assert x == y
  jest.mock()   ≈   unittest.mock.patch / MagicMock
"""

from __future__ import annotations

import asyncio
import sys
from typing import Any
from unittest.mock import MagicMock, Mock, patch


# ---------------------------------------------------------------------------
# 1. pytest basics — test discovery and naming conventions
# ---------------------------------------------------------------------------
# pytest discovers tests automatically:
#   - Files: test_*.py or *_test.py
#   - Functions: def test_*()
#   - Classes: class Test* (methods def test_*())
#
# JS: describe("module", () => { it("does X", () => { ... }) })
# Py: def test_x(): ...  OR  class TestModule: def test_x(self): ...

def add(a: int, b: int) -> int:
    """Simple function to test — demonstrating test discovery."""
    return a + b


def is_palindrome(s: str) -> bool:
    """Return True if the string reads the same forwards and backwards."""
    cleaned = s.lower().replace(" ", "")
    return cleaned == cleaned[::-1]


# ---------------------------------------------------------------------------
# 2. assert — pytest rewrites for better output
# ---------------------------------------------------------------------------
# JS: expect(result).toBe(5); expect(arr).toContain("hello");
# Py: assert result == 5; assert "hello" in arr
#
# When an assertion fails, pytest shows the actual values:
#   AssertionError: assert 4 == 5
#     + where 4 = add(2, 2)
# This is more informative than Jest's "Expected: 5, Received: 4"

def demonstrate_assertion_styles() -> None:
    """Show various assertion patterns — run these manually to see output."""
    assert add(2, 3) == 5                         # equality
    assert is_palindrome("racecar")               # truthiness
    assert not is_palindrome("hello")             # negation
    assert "hello" in ["hello", "world"]          # membership
    assert len([1, 2, 3]) == 3                    # length
    assert isinstance(42, int)                    # type check
    assert add(2, 3) != 6                         # inequality
    assert 0 < add(1, 1) < 10                     # chained comparison


# ---------------------------------------------------------------------------
# 3. Fixtures — pytest's dependency injection
# ---------------------------------------------------------------------------
# JS: beforeEach(() => { db = new Database() })
#     afterEach(() => { db.close() })
# Py: @pytest.fixture — injected as function parameter
#
# Fixtures can have setup AND teardown (using yield):
#
# @pytest.fixture
# def database():
#     db = Database()      # setup (like beforeEach)
#     yield db             # the fixture value injected into the test
#     db.close()           # teardown (like afterEach)
#
# def test_insert(database):  # database fixture auto-injected
#     database.insert({"id": 1})
#     assert database.count() == 1
#
# Scope controls how often the fixture is created:
#   function  — new instance per test function (default, like beforeEach)
#   class     — shared within a test class
#   module    — shared within a test file
#   session   — shared across ALL tests (like beforeAll at top level)


# ---------------------------------------------------------------------------
# 4. conftest.py — shared fixtures across test files
# ---------------------------------------------------------------------------
# Fixtures in conftest.py are available to all tests in the same directory
# and subdirectories — no import needed.
#
# Structure:
# tests/
#   conftest.py        ← fixtures available to all tests/
#   test_api.py
#   test_db.py
#   integration/
#     conftest.py      ← fixtures available only to tests/integration/
#     test_users.py
#
# Example conftest.py:
#
# import pytest
# from myapp.database import Database
#
# @pytest.fixture(scope="session")
# def db_connection():
#     """Expensive connection — created ONCE for all tests."""
#     conn = Database.connect("postgresql://localhost/test")
#     yield conn
#     conn.close()
#
# @pytest.fixture
# def clean_db(db_connection):
#     """Clean DB state before each test (uses session-scoped connection)."""
#     db_connection.execute("TRUNCATE users, posts CASCADE")
#     yield db_connection


# ---------------------------------------------------------------------------
# 5. parametrize — test multiple inputs
# ---------------------------------------------------------------------------
# JS: it.each([...])([args], (a, b) => { expect(fn(a, b)).toBe(result) })
# Py: @pytest.mark.parametrize("a,b,expected", [(1, 2, 3), (0, 0, 0)])
#
# Shown in the test file: see test_ch12.py for working examples

def multiply(a: int, b: int) -> int:
    """Function tested with @pytest.mark.parametrize."""
    return a * b


def clamp(value: float, lo: float, hi: float) -> float:
    """Clamp value to [lo, hi] range."""
    return max(lo, min(hi, value))


# ---------------------------------------------------------------------------
# 6. pytest.raises — testing exceptions
# ---------------------------------------------------------------------------
# JS: expect(() => fn()).toThrow(Error); expect(() => fn()).toThrowError("msg")
# Py: with pytest.raises(ValueError): fn()
#     with pytest.raises(ValueError, match="message"): fn()

def divide(a: float, b: float) -> float:
    """Raise ZeroDivisionError when b is zero."""
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return a / b


def parse_positive(value: str) -> int:
    """Parse a positive integer from a string."""
    result = int(value)
    if result <= 0:
        raise ValueError(f"Expected positive, got {result}")
    return result


# ---------------------------------------------------------------------------
# 7. tmp_path and monkeypatch — built-in fixtures
# ---------------------------------------------------------------------------
# tmp_path: pytest provides a temporary directory unique to each test
# monkeypatch: safely override env vars, attributes, functions
#
# Example — tmp_path:
# def test_write_file(tmp_path):
#     file = tmp_path / "data.txt"   # pathlib.Path
#     file.write_text("hello")
#     assert file.read_text() == "hello"
#
# Example — monkeypatch:
# def test_env_var(monkeypatch):
#     monkeypatch.setenv("API_KEY", "test-key")
#     assert os.environ["API_KEY"] == "test-key"
#     # Automatically restored after test — no cleanup needed!
#
# def test_time(monkeypatch):
#     monkeypatch.setattr(time, "time", lambda: 1000.0)
#     assert time.time() == 1000.0


# ---------------------------------------------------------------------------
# 8. Mocking with unittest.mock
# ---------------------------------------------------------------------------
# JS: jest.mock("./module"); jest.fn(); jest.spyOn(obj, "method")
# Py: Mock(), MagicMock(), patch(), patch.object()
#
# patch() temporarily replaces an object during the test.
# It's a decorator or context manager — restores original after test.

class EmailService:
    """Demonstrates mocking: replaces this service in tests."""

    def send(self, to: str, subject: str, body: str) -> bool:
        """Send an email — in tests we mock this to avoid real emails."""
        # In real code: call SMTP or an external API
        raise NotImplementedError("Real email sending not implemented in demo")


class UserRegistration:
    """Business logic that depends on EmailService — can be tested with mocks."""

    def __init__(self, email_service: EmailService) -> None:
        self.email_service = email_service

    def register(self, username: str, email: str) -> dict[str, Any]:
        """Register a user and send a welcome email."""
        user = {"username": username, "email": email, "id": 1}
        sent = self.email_service.send(
            to=email,
            subject="Welcome!",
            body=f"Hello, {username}!",
        )
        return {"user": user, "email_sent": sent}


def demonstrate_mock_usage() -> dict[str, Any]:
    """Show how to use Mock and MagicMock directly."""
    # Create a mock object — any attribute access or call works
    mock_service = Mock(spec=EmailService)
    mock_service.send.return_value = True   # configure return value

    # Inject mock into the class under test
    registration = UserRegistration(mock_service)
    result = registration.register("alice", "alice@example.com")

    # Verify the mock was called correctly
    mock_service.send.assert_called_once()
    call_args = mock_service.send.call_args
    return {
        "result": result,
        "called_with_email": call_args.kwargs.get("to") or call_args.args[0],
    }


def demonstrate_patch_context_manager() -> str:
    """Show patch() as a context manager — like jest.mock() per test."""
    with patch.object(EmailService, "send", return_value=True) as mock_send:
        service = EmailService()
        service.send("a@b.com", "Hi", "Body")
        assert mock_send.called
        return f"send called {mock_send.call_count} time(s)"


# ---------------------------------------------------------------------------
# 9. Testing async code — pytest-asyncio
# ---------------------------------------------------------------------------
# JS: it("async test", async () => { await expect(fn()).resolves.toBe(42) })
# Py: @pytest.mark.asyncio  (or asyncio_mode="auto" in pyproject.toml)
#
# With asyncio_mode = "auto" (set in pyproject.toml), async test functions
# are automatically recognized — no decorator needed.
#
# @pytest.mark.asyncio                          ← manual mode
# async def test_my_async_function():
#     result = await my_async_function()
#     assert result == expected_value
#
# async def test_my_async_function():           ← auto mode (our setup)
#     result = await my_async_function()
#     assert result == expected_value

async def async_double(n: int) -> int:
    """Simple async function for demonstrating async testing."""
    await asyncio.sleep(0)
    return n * 2


async def async_fetch_status(url: str) -> int:
    """Simulate async HTTP — returns status code."""
    await asyncio.sleep(0.01)
    return 200 if url.startswith("https://") else 404


# ---------------------------------------------------------------------------
# 10. Coverage — pytest --cov
# ---------------------------------------------------------------------------
# JS: jest --coverage  or  vitest --coverage
# Py: pytest --cov=src --cov-report=html
#
# Install: uv add --dev pytest-cov
#
# Run:
#   pytest --cov=src/chapters --cov-report=term-missing
#   pytest --cov=src/chapters --cov-report=html   # opens htmlcov/index.html
#
# .coveragerc or pyproject.toml:
# [tool.coverage.run]
# source = ["src"]
# omit = ["*/tests/*"]
#
# [tool.coverage.report]
# exclude_lines = ["raise NotImplementedError", "if __name__ == '__main__':"]
# fail_under = 80   # fail if coverage < 80%


# ---------------------------------------------------------------------------
# Exercise 1: fixture pattern (conceptual — see test_ch12.py for TODO)
# ---------------------------------------------------------------------------
# The fixture pattern is demonstrated in tests/test_ch12.py.
# This function shows the Calculator class to test:

class Calculator:
    """
    Exercise: write at least 5 pytest tests for this class.
    Use @pytest.mark.parametrize for at least one test.
    See test_ch12.py for the TODO block.
    """

    def add(self, a: float, b: float) -> float:
        return a + b

    def subtract(self, a: float, b: float) -> float:
        return a - b

    def multiply(self, a: float, b: float) -> float:
        return a * b

    def divide(self, a: float, b: float) -> float:
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        return a / b


# ---------------------------------------------------------------------------
# Main demonstration block
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("Chapter 12: Testing with pytest")
    print("=" * 60)

    print("\n--- Basic functions ---")
    print(f"add(2, 3) = {add(2, 3)}")
    print(f"is_palindrome('racecar') = {is_palindrome('racecar')}")
    print(f"is_palindrome('hello') = {is_palindrome('hello')}")
    print(f"divide(10, 2) = {divide(10, 2)}")
    try:
        divide(10, 0)
    except ZeroDivisionError as e:
        print(f"divide(10, 0) raises: {e}")

    print("\n--- Mock demonstration ---")
    mock_result = demonstrate_mock_usage()
    print(f"Mock result: {mock_result}")

    patch_result = demonstrate_patch_context_manager()
    print(f"Patch result: {patch_result}")

    print("\n--- Async function ---")
    result = asyncio.run(async_double(21))
    print(f"async_double(21) = {result}")

    status = asyncio.run(async_fetch_status("https://example.com"))
    print(f"async_fetch_status('https://...') = {status}")

    print("\n--- Calculator ---")
    calc = Calculator()
    print(f"calc.add(3, 4) = {calc.add(3, 4)}")
    print(f"calc.multiply(3, 4) = {calc.multiply(3, 4)}")

    print("\nRun tests: uv run pytest tests/test_ch12.py")
    sys.exit(0)
