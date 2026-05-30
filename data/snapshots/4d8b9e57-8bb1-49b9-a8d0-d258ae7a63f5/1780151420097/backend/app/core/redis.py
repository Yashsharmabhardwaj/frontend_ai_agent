import json
from typing import Any, Optional, List
import redis.asyncio as redis

from app.core.config import settings

# Global Redis client
_redis_client: Optional[redis.Redis] = None


async def get_redis() -> redis.Redis:
    """Get or create Redis client."""
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
    return _redis_client


async def close_redis() -> None:
    """Close Redis connection."""
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None


async def cache_get(key: str) -> Optional[Any]:
    """Get value from cache."""
    r = await get_redis()
    value = await r.get(key)
    if value is None:
        return None
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value


async def cache_set(
    key: str,
    value: Any,
    expire: Optional[int] = None
) -> None:
    """Set value in cache with optional expiration in seconds."""
    r = await get_redis()
    if isinstance(value, (dict, list)):
        value = json.dumps(value)
    await r.set(key, value, ex=expire)


async def cache_delete(key: str) -> None:
    """Delete value from cache."""
    r = await get_redis()
    await r.delete(key)


async def cache_exists(key: str) -> bool:
    """Check if key exists in cache."""
    r = await get_redis()
    return await r.exists(key) > 0


async def publish_message(channel: str, message: Any) -> int:
    """Publish message to Redis channel."""
    r = await get_redis()
    return await r.publish(channel, json.dumps(message))


async def subscribe_channel(channel: str):
    """Subscribe to Redis channel."""
    r = await get_redis()
    pubsub = r.pubsub()
    await pubsub.subscribe(channel)
    return pubsub
