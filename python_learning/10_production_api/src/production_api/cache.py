"""Redis caching layer."""
import json

import redis.asyncio as redis

from production_api.config import settings

_client: redis.Redis | None = None  # type: ignore[type-arg]


def get_redis() -> redis.Redis:  # type: ignore[type-arg]
    """Return (and lazily create) the shared Redis client."""

    global _client

    if _client is None:
        _client = redis.from_url(settings.redis_url)

    return _client


async def cache_get(key: str) -> dict | None:  # type: ignore[type-arg]
    """
    Get a JSON-serialised value from the cache.

    Returns:
        Deserialised dict, or None if the key does not exist.
    """

    raw = await get_redis().get(key)

    if raw is None:
        return None

    return json.loads(raw)


async def cache_set(key: str, value: dict, ttl: int | None = None) -> None:  # type: ignore[type-arg]
    """
    Serialise value as JSON and store it in the cache.

    Args:
        key: Cache key.
        value: JSON-serialisable dict.
        ttl: Time-to-live in seconds. Defaults to settings.cache_ttl_seconds.
    """

    expire = ttl if ttl is not None else settings.cache_ttl_seconds

    await get_redis().set(key, json.dumps(value), ex=expire)


async def cache_delete(key: str) -> None:
    """Delete a key from the cache."""

    await get_redis().delete(key)
