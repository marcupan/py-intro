"""Shared fixtures for cli-file-search tests."""
import pytest
from pathlib import Path


@pytest.fixture
def sample_dir(tmp_path: Path) -> Path:
    """Create a sample directory structure for testing."""
    # Create sample Python files
    (tmp_path / "main.py").write_text(
        "def hello():\n    print('Hello, World!')\n\nhello()\n"
    )
    (tmp_path / "utils.py").write_text(
        "def add(a: int, b: int) -> int:\n    return a + b\n\ndef hello_util():\n    pass\n"
    )
    subdir = tmp_path / "subdir"
    subdir.mkdir()
    (subdir / "nested.py").write_text(
        "# Hello nested file\nclass HelloClass:\n    pass\n"
    )
    # Binary file — should not crash the searcher (UnicodeDecodeError expected internally)
    (tmp_path / "binary.bin").write_bytes(b"\x00\x01\x02\x03")
    return tmp_path
