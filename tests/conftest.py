"""
Pytest configuration and shared fixtures for python-intro test suite.

How to run:
    uv run pytest              # all tests
    uv run pytest tests/       # all tests (explicit path)
    uv run pytest tests/test_ch01.py -v   # single chapter, verbose
    uv run pytest -k "exercise" -v        # only exercise tests

The src/ directory is added to sys.path so tests can import chapters directly:
    from chapters.ch01_variables_types import ...
"""

import sys
from pathlib import Path

# Add src/ to sys.path so chapter modules are importable without package install.
# This mirrors the behaviour of `pip install -e .` but without requiring it.
_SRC_DIR = Path(__file__).parent.parent / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))
