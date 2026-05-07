"""Test fixtures for production_api.

Uses an in-memory SQLite database (aiosqlite) and mocks Redis to avoid
requiring external services during testing.
"""
from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from production_api.database import Base, get_session
from production_api.routes import app

# ---------------------------------------------------------------------------
# In-memory async SQLite — a fresh DB per test session
# ---------------------------------------------------------------------------

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

_test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
_test_session_maker = async_sessionmaker(_test_engine, expire_on_commit=False)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def create_tables() -> AsyncGenerator[None, None]:
    """Create all tables once for the test session."""
    async with _test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with _test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(autouse=True)
async def clean_tables() -> AsyncGenerator[None, None]:
    """Truncate all tables between tests for isolation."""
    yield
    async with _test_engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            await conn.execute(table.delete())


async def override_get_session() -> AsyncGenerator[AsyncSession, None]:
    async with _test_session_maker() as session:
        yield session


# ---------------------------------------------------------------------------
# Mock Redis — cache operations become no-ops that return None
# ---------------------------------------------------------------------------


@pytest.fixture(autouse=True)
def mock_redis() -> AsyncGenerator[None, None]:
    """Replace all cache functions with AsyncMock no-ops."""
    with (
        patch("production_api.routes.cache_get", new=AsyncMock(return_value=None)),
        patch("production_api.routes.cache_set", new=AsyncMock()),
        patch("production_api.routes.cache_delete", new=AsyncMock()),
    ):
        yield  # type: ignore[misc]


# ---------------------------------------------------------------------------
# TestClient with dependency override
# ---------------------------------------------------------------------------


@pytest.fixture
def client() -> TestClient:
    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as c:
        yield c  # type: ignore[misc]
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    app.dependency_overrides[get_session] = override_get_session
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as c:
        yield c
    app.dependency_overrides.clear()
