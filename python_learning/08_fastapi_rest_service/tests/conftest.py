"""FastAPI test fixtures."""
import pytest
from fastapi.testclient import TestClient

from rest_service.routes import app, repo


@pytest.fixture(autouse=True)
def clear_repo() -> None:
    """Reset the in-memory repository before each test."""
    repo._notes.clear()
    repo._next_id = 1


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
