"""Shared fixtures for task-manager-sqlite tests."""
import pytest

from task_manager.db import TaskRepository


@pytest.fixture
def repo() -> TaskRepository:
    """In-memory SQLite repository — no files created, isolated per test."""
    return TaskRepository(":memory:")
