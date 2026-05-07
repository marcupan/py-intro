"""Demonstrates fixture patterns: scoping, factories, tmp_path, monkeypatch."""
import os
from pathlib import Path

import pytest

from testing_patterns.examples import FileProcessor


# ---------------------------------------------------------------------------
# tmp_path — built-in fixture for isolated temp directories
# ---------------------------------------------------------------------------


def test_file_processor_process_strips_blank_lines(tmp_path: Path) -> None:
    p = tmp_path / "data.txt"
    p.write_text("  hello  \n\n  world  \n")
    processor = FileProcessor()
    result = processor.process(p)
    assert result == ["hello", "world"]


def test_file_processor_count_words(tmp_path: Path) -> None:
    p = tmp_path / "words.txt"
    p.write_text("apple banana apple\nbanana cherry\n")
    processor = FileProcessor()
    counts = processor.count_words(p)
    assert counts["apple"] == 2
    assert counts["banana"] == 2
    assert counts["cherry"] == 1


def test_file_processor_empty_file(tmp_path: Path) -> None:
    p = tmp_path / "empty.txt"
    p.write_text("")
    processor = FileProcessor()
    assert processor.process(p) == []


# ---------------------------------------------------------------------------
# Fixture using the shared conftest sample_text_file fixture
# ---------------------------------------------------------------------------


def test_sample_text_file_word_count(sample_text_file: Path) -> None:
    processor = FileProcessor()
    counts = processor.count_words(sample_text_file)
    assert counts["hello"] == 2
    assert counts["world"] == 1
    assert counts["python"] == 1


# ---------------------------------------------------------------------------
# monkeypatch — patch environment variables and builtins
# ---------------------------------------------------------------------------


def get_greeting(name: str) -> str:
    env_prefix = os.environ.get("GREETING_PREFIX", "Hello")
    return f"{env_prefix}, {name}!"


def test_greeting_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GREETING_PREFIX", raising=False)
    assert get_greeting("Alice") == "Hello, Alice!"


def test_greeting_custom_prefix(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GREETING_PREFIX", "Hi")
    assert get_greeting("Bob") == "Hi, Bob!"


# ---------------------------------------------------------------------------
# Fixture factory — returns a callable that creates configured objects
# ---------------------------------------------------------------------------


@pytest.fixture
def make_text_file(tmp_path: Path):  # type: ignore[no-untyped-def]
    """Factory fixture: returns a helper that writes a file with given content."""

    def _make(filename: str, content: str) -> Path:
        p = tmp_path / filename
        p.write_text(content)
        return p

    return _make


def test_fixture_factory_creates_multiple_files(make_text_file: object) -> None:
    from collections.abc import Callable

    factory: Callable[[str, str], Path] = make_text_file  # type: ignore[assignment]
    f1 = factory("a.txt", "one two three")
    f2 = factory("b.txt", "four five")
    processor = FileProcessor()
    assert len(processor.process(f1)) == 1
    assert len(processor.process(f2)) == 1


# ---------------------------------------------------------------------------
# Scope demo — module-scoped fixture (setup runs once per module)
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def expensive_resource() -> dict[str, int]:
    """Simulates an expensive setup that should only happen once per test module."""
    return {"computed_value": 42}


def test_expensive_resource_first_use(expensive_resource: dict[str, int]) -> None:
    assert expensive_resource["computed_value"] == 42


def test_expensive_resource_second_use(expensive_resource: dict[str, int]) -> None:
    # Same object — module scope means no re-initialisation between tests
    assert expensive_resource["computed_value"] == 42
