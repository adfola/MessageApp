import logging

import redis.asyncio as redis_lib

from app.core.config import settings

redis_client = redis_lib.from_url(
    settings.redis_url,
    decode_responses=True,
)


async def get_redis() -> redis_lib.Redis:
    return redis_client


async def close_redis() -> None:
    try:
        await redis_client.aclose()
    except Exception as exc:
        logging.warning("Redis shutdown warning: %s", exc)


async def check_redis_connection() -> bool:
    try:
        await redis_client.ping()
        return True
    except Exception:
        return False