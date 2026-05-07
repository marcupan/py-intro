"""Demonstrates async testing with pytest-asyncio."""
import asyncio
from unittest.mock import AsyncMock, patch

import pytest

from testing_patterns.examples import async_fetch


# ---------------------------------------------------------------------------
# Basic async test — asyncio_mode = "auto" in pyproject.toml means
# no @pytest.mark.asyncio decorator is needed.
# ---------------------------------------------------------------------------


async def test_async_fetch_returns_status_200() -> None:
    result = await async_fetch("https://example.com", delay=0.0)
    assert result["status"] == 200


async def test_async_fetch_includes_url() -> None:
    url = "https://test.example.org/path"
    result = await async_fetch(url, delay=0.0)
    assert result["url"] == url


# ---------------------------------------------------------------------------
# Concurrent async test — run multiple coroutines with gather
# ---------------------------------------------------------------------------


async def test_gather_multiple_fetches() -> None:
    urls = [f"https://example.com/{i}" for i in range(5)]
    results = await asyncio.gather(*[async_fetch(u, delay=0.0) for u in urls])

    assert len(results) == 5
    assert all(r["status"] == 200 for r in results)


async def test_gather_preserves_order() -> None:
    """asyncio.gather preserves the order of the input coroutines."""
    urls = ["https://a.com", "https://b.com", "https://c.com"]
    results = await asyncio.gather(*[async_fetch(u, delay=0.0) for u in urls])
    returned_urls = [r["url"] for r in results]
    assert returned_urls == urls


# ---------------------------------------------------------------------------
# Mock async function with AsyncMock
# ---------------------------------------------------------------------------


async def test_async_fetch_can_be_mocked() -> None:
    """AsyncMock lets us replace async_fetch without real I/O."""
    fake_result = {"url": "https://mocked.com", "status": 418}

    with patch("testing_patterns.examples.async_fetch", new=AsyncMock(return_value=fake_result)):
        from testing_patterns.examples import async_fetch as patched_fetch  # re-import to get patched version
        result = await patched_fetch("https://mocked.com")

    assert result["status"] == 418


async def test_async_mock_called_with_correct_args() -> None:
    """Verify the arguments passed to an async function."""
    mock_fn = AsyncMock(return_value={"url": "x", "status": 200})

    await mock_fn("https://verified.com", delay=0.05)

    mock_fn.assert_called_once_with("https://verified.com", delay=0.05)


# ---------------------------------------------------------------------------
# Timeout test — ensure coroutine completes within a bound
# ---------------------------------------------------------------------------


async def test_async_fetch_completes_quickly() -> None:
    """async_fetch with delay=0 should resolve almost instantly."""
    result = await asyncio.wait_for(async_fetch("https://fast.com", delay=0.0), timeout=1.0)
    assert result["status"] == 200
