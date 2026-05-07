"""Shared fixtures for testing_patterns test suite."""
from pathlib import Path

import pytest

from testing_patterns.examples import FileProcessor, UserService


@pytest.fixture
def file_processor() -> FileProcessor:
    return FileProcessor()


@pytest.fixture
def sample_text_file(tmp_path: Path) -> Path:
    """Write a small text file and return its path."""

    p = tmp_path / "sample.txt"
    p.write_text("hello world\nhello python\nfoo bar\n")

    return p


@pytest.fixture
def mock_api_client(mocker: object = None) -> object:  # type: ignore[assignment]
    """
    Return a simple object used as a stand-in for an API client.

    Tests that need call assertions should build their own MagicMock locally.
    This fixture just demonstrates a shared dependency.
    """
    from unittest.mock import MagicMock

    client = MagicMock()
    client.fetch.return_value = {"id": 1, "name": "Alice"}
    client.post.return_value = {"id": 2, "name": "Bob", "email": "bob@example.com"}

    return client
