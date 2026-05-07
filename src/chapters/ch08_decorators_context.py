"""
Chapter 08: Decorators & Context Managers

Both are Python features with no direct JS equivalent:
  - Decorators: design pattern baked into syntax — JS has Stage 3 decorators,
    but they are class-only and work differently
  - Context managers: `with` statement for resource management — JS has no
    equivalent; closest is try/finally but much more verbose

Key ideas:
  - Functions are first-class objects — can be passed and returned
  - Closures capture surrounding state with `nonlocal`
  - Decorators transform functions at definition time
  - Context managers handle setup/teardown via __enter__/__exit__
"""

import functools
import shutil
import tempfile
import time
from collections.abc import Callable, Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])
T = TypeVar("T")


# ---------------------------------------------------------------------------
# 1. Functions as first-class objects
# ---------------------------------------------------------------------------
# In Python (and JS), functions can be passed as arguments, returned, and
# stored in variables.

def apply_twice(func: Callable[[int], int], value: int) -> int:
    """Apply a function to a value twice."""
    return func(func(value))


def make_adder(n: int) -> Callable[[int], int]:
    """Return a new function that adds n to its argument."""

    def adder(x: int) -> int:
        return x + n

    return adder  # returning a function — closure over n


# ---------------------------------------------------------------------------
# 2. Closures and nonlocal
# ---------------------------------------------------------------------------
# A closure captures variables from its enclosing scope.
# `nonlocal` is needed to ASSIGN to a variable from the enclosing scope.
# JS: closures work the same, but use `let` in the outer scope instead.

def make_counter(start: int = 0) -> Callable[[], int]:
    """Return a counter function that increments each call."""
    count = start

    def counter() -> int:
        nonlocal count  # without nonlocal, `count += 1` would create a local var
        count += 1
        return count

    return counter


# ---------------------------------------------------------------------------
# 3. Basic decorator — @decorator syntax and functools.wraps
# ---------------------------------------------------------------------------
# A decorator is a function that takes a function and returns a new function.
# @decorator is syntactic sugar for: func = decorator(func)
# functools.wraps copies __name__, __doc__, __annotations__ from the original.

def uppercase(func: Callable[..., str]) -> Callable[..., str]:
    """Decorator that uppercases the return value of a string function."""

    @functools.wraps(func)  # preserves original function metadata
    def wrapper(*args: Any, **kwargs: Any) -> str:
        result = func(*args, **kwargs)
        return result.upper()

    return wrapper


@uppercase
def greet(name: str) -> str:
    """Return a greeting message."""
    return f"hello, {name}"


# ---------------------------------------------------------------------------
# 4. Decorator with arguments — factory pattern
# ---------------------------------------------------------------------------
# When a decorator takes arguments, you need an extra layer of nesting:
# @decorator(arg)  is  func = decorator(arg)(func)

def repeat(times: int) -> Callable[[Callable[..., None]], Callable[..., None]]:
    """Decorator factory that runs a function `times` times."""

    def decorator(func: Callable[..., None]) -> Callable[..., None]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> None:
            for _ in range(times):
                func(*args, **kwargs)

        return wrapper

    return decorator


# ---------------------------------------------------------------------------
# 5. Practical decorators
# ---------------------------------------------------------------------------

def timer(func: F) -> F:
    """Measure and print the execution time of a function."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        # Store timing as attribute rather than printing — more testable
        wrapper.last_call_seconds = elapsed  # type: ignore[attr-defined]
        return result

    wrapper.last_call_seconds = 0.0  # type: ignore[attr-defined]
    return func.__class__.__new__(func.__class__)  # type: ignore[misc]


def timer_v2(func: Callable[..., Any]) -> Callable[..., Any]:
    """Timer decorator — stores elapsed time on wrapper.last_call_seconds."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        wrapper.last_call_seconds = elapsed  # type: ignore[attr-defined]
        return result

    wrapper.last_call_seconds = 0.0  # type: ignore[attr-defined]
    return wrapper


def retry(
        times: int = 3,
        exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """
    Decorator factory that retries a function on failure.

    Args:
        times: maximum number of attempts
        exceptions: exception types to catch and retry
    """

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            last_exc: Exception | None = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exc = e
            # All attempts exhausted — re-raise the last exception
            assert last_exc is not None
            raise last_exc

        return wrapper

    return decorator


# ---------------------------------------------------------------------------
# 6. Class-based decorator — using __call__
# ---------------------------------------------------------------------------
# Useful when the decorator needs to maintain state between calls.

class CallCounter:
    """Decorator that counts how many times a function has been called."""

    def __init__(self, func: Callable[..., Any]) -> None:
        functools.update_wrapper(self, func)  # same as @functools.wraps
        self._func = func
        self.call_count = 0

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        self.call_count += 1
        return self._func(*args, **kwargs)


@CallCounter
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


# ---------------------------------------------------------------------------
# 7. Stacking decorators — order matters
# ---------------------------------------------------------------------------
# Decorators are applied BOTTOM-UP at definition time.
# @A @B def f() is equivalent to: f = A(B(f))
# So at call time, A's wrapper runs FIRST (outer), then B's wrapper.

def bold(func: Callable[..., str]) -> Callable[..., str]:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> str:
        return f"<b>{func(*args, **kwargs)}</b>"

    return wrapper


def italic(func: Callable[..., str]) -> Callable[..., str]:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> str:
        return f"<i>{func(*args, **kwargs)}</i>"

    return wrapper


# Application order (bottom-up): italic first, then bold wraps that
# So call order: bold wrapper → italic wrapper → original function
@bold
@italic
def styled_text(text: str) -> str:
    """Return decorated text."""
    return text


# ---------------------------------------------------------------------------
# 8. functools.lru_cache and functools.cache
# ---------------------------------------------------------------------------
# Built-in memoization. lru_cache(maxsize=N) keeps the N most recent calls.
# cache is equivalent to lru_cache(maxsize=None) — unbounded cache.

@functools.lru_cache(maxsize=128)
def fibonacci(n: int) -> int:
    """Fibonacci with memoization — without cache this would be O(2^n)."""
    if n < 2:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


@functools.cache  # Python 3.9+, equivalent to lru_cache(maxsize=None)
def factorial(n: int) -> int:
    """Factorial with unbounded memoization cache."""
    if n <= 1:
        return 1
    return n * factorial(n - 1)


# ---------------------------------------------------------------------------
# 9. Context manager with class — __enter__ and __exit__
# ---------------------------------------------------------------------------
# __enter__: called on `with` entry, return value bound to `as` target
# __exit__: called on exit, receives (exc_type, exc_val, exc_tb)
#   - return True: suppress the exception
#   - return False/None: let exception propagate

class Timer:
    """Context manager that measures the duration of a block."""

    def __init__(self) -> None:
        self.elapsed: float = 0.0
        self._start: float = 0.0

    def __enter__(self) -> "Timer":
        self._start = time.perf_counter()
        return self  # value available as `as` target

    def __exit__(
            self,
            exc_type: type[BaseException] | None,
            exc_val: BaseException | None,
            exc_tb: object,
    ) -> bool:
        self.elapsed = time.perf_counter() - self._start
        return False  # do not suppress exceptions


class ManagedResource:
    """Example of a resource that must be explicitly opened and closed."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.is_open = False

    def __enter__(self) -> "ManagedResource":
        self.is_open = True
        return self

    def __exit__(
            self,
            exc_type: type[BaseException] | None,
            exc_val: BaseException | None,
            exc_tb: object,
    ) -> bool:
        self.is_open = False
        # Returning False lets exceptions propagate — usually the right choice
        return False


# ---------------------------------------------------------------------------
# 10. Context manager with @contextmanager
# ---------------------------------------------------------------------------
# The simplest way to write a context manager for a function-like resource.
# Code before `yield` runs on enter; code after `yield` runs on exit.

@contextmanager
def temp_directory(prefix: str = "test_") -> Generator[Path, None, None]:
    """Create a temporary directory and clean it up afterwards."""
    path = Path(tempfile.mkdtemp(prefix=prefix))
    try:
        yield path  # caller receives this value as `as` target
    finally:
        shutil.rmtree(path, ignore_errors=True)  # always clean up


@contextmanager
def managed_transaction(db: dict[str, object]) -> Generator[dict[str, object], None, None]:
    """Simulate a database transaction — rollback on exception."""
    snapshot = dict(db)  # save state before transaction
    try:
        yield db  # caller modifies db directly
        # If we reach here, no exception — transaction committed
    except Exception:
        db.clear()
        db.update(snapshot)  # rollback to snapshot
        raise  # re-raise to signal failure


# ---------------------------------------------------------------------------
# Exercises
# ---------------------------------------------------------------------------

def memoize(func: Callable[..., T]) -> Callable[..., T]:
    """
    Implement a memoization decorator using a plain dict cache.
    Cache function results by args (assume all args are hashable).
    Do NOT use functools.lru_cache or functools.cache.

    The returned function must have a `cache` attribute (the dict) so tests
    can inspect it.

    Examples:
        @memoize
        def expensive(n: int) -> int:
            return n * n

        expensive(5)   # computes n*n, stores in cache
        expensive(5)   # returns cached value, does NOT recompute
    """

    cache: dict[Any, T] = {}

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> T:
        key = (args, frozenset(kwargs.items()))

        if key not in cache:
            cache[key] = func(*args, **kwargs)

        return cache[key]

    wrapper.cache = cache

    return wrapper


class TempDirectory:
    """
    Context manager that creates a temporary directory on enter
    and deletes it (with all contents) on exit.

    Usage:
        with TempDirectory(prefix="my_test_") as tmpdir:
            (tmpdir / "file.txt").write_text("hello")
            assert tmpdir.exists()
        # tmpdir is deleted here

    The `path` attribute stores the Path after __enter__ is called.
    """

    def __init__(self, prefix: str = "tmp_") -> None:
        self.prefix = prefix
        self.path: Path | None = None

    def __enter__(self) -> Path | None:
        """Create the temporary directory and return its Path."""

        dir_name = tempfile.mkdtemp(prefix=self.prefix)
        self.path = Path(dir_name)

        return self.path

    def __exit__(
            self,
            exc_type: type[BaseException] | None,
            exc_val: BaseException | None,
            exc_tb: object,
    ) -> bool:
        """Delete the directory and all its contents unconditionally."""
        if self.path and self.path.exists():
            shutil.rmtree(self.path)

        return False


# ---------------------------------------------------------------------------
# Main demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=== Chapter 08: Decorators & Context Managers ===\n")

    print("1. Higher-order functions:")
    double = make_adder(0)
    add5 = make_adder(5)
    print(f"   apply_twice(lambda x: x+3, 10) = {apply_twice(lambda x: x + 3, 10)}")
    print(f"   make_adder(5)(10) = {add5(10)}\n")

    print("2. Counter closure:")
    counter = make_counter()
    print(f"   Calls: {counter()}, {counter()}, {counter()}\n")

    print("3. @uppercase decorator:")
    print(f"   greet('world') = {greet('world')}")
    print(f"   greet.__name__ = {greet.__name__}\n")

    print("4. Stacking decorators:")
    print(f"   styled_text('hello') = {styled_text('hello')}\n")

    print("5. Class-based CallCounter:")
    add(1, 2)
    add(3, 4)
    print(f"   add called {add.call_count} times\n")

    print("6. lru_cache fibonacci:")
    print(f"   fibonacci(10) = {fibonacci(10)}")
    print(f"   cache_info: {fibonacci.cache_info()}\n")

    print("7. @contextmanager temp_directory:")
    with temp_directory() as tmpdir:
        (tmpdir / "test.txt").write_text("hello")
        print(f"   tmpdir exists: {tmpdir.exists()}")
        print(f"   files: {list(tmpdir.iterdir())}")
    print(f"   tmpdir exists after exit: {tmpdir.exists()}\n")

    print("8. Timer context manager:")
    with Timer() as t:
        _ = sum(range(100_000))
    print(f"   elapsed: {t.elapsed:.6f}s\n")

    print("9. Managed transaction — rollback on error:")
    db: dict[str, object] = {"balance": 100}
    try:
        with managed_transaction(db) as txn:
            txn["balance"] = 50
            raise ValueError("payment failed")
    except ValueError:
        pass
    print(f"   db after failed txn: {db}\n")

    print("Done.")
