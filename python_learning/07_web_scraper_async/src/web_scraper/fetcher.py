"""Async HTTP fetcher."""
import asyncio
from dataclasses import dataclass

import aiohttp


@dataclass
class FetchResult:
    url: str
    status: int
    content: str
    error: str | None = None


async def fetch_url(
        session: aiohttp.ClientSession, url: str, timeout: float = 10.0
) -> FetchResult:
    """
    Fetch a URL and return a FetchResult.

    Args:
        session: Shared aiohttp ClientSession.
        url: URL to fetch.
        timeout: Request timeout in seconds.

    Returns:
        FetchResult with status, content, and optional error message.
    """

    try:
        async with asyncio.timeout(timeout):
            async with session.get(url) as resp:
                text = await resp.text()

                return FetchResult(url, status=resp.status, content=text)
    except asyncio.TimeoutError:
        return FetchResult(url, status=0, content="", error="timeout")
    except aiohttp.ClientError as exc:
        return FetchResult(url, status=0, content="", error=str(exc))


async def fetch_many(urls: list[str], concurrency: int = 5) -> list[FetchResult]:
    """
    Fetch multiple URLs concurrently with limited concurrency.

    Args:
        urls: List of URLs to fetch.
        concurrency: Maximum number of simultaneous in-flight requests.

    Returns:
        List of FetchResult objects in the same order as the input URLs.
    """

    semaphore = asyncio.Semaphore(concurrency)

    async with aiohttp.ClientSession() as session:
        async def _fetch(url: str):
            async with semaphore:
                return await fetch_url(session, url)

        return list(await asyncio.gather(*[_fetch(u) for u in urls]))
