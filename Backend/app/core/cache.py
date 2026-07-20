"""
Cache service — Redis-backed with in-memory fallback.

TTL Constants (seconds):
  USER_PROFILE_TTL    = 300   (5 min)
  FRIENDS_LIST_TTL    = 120   (2 min)
  NOTIFICATIONS_TTL   = 60    (1 min)
  CHAT_LIST_TTL       = 30    (30 sec)
"""
from __future__ import annotations

import json
import time
from typing import Any, Callable, TypeVar

from app.db.redis import get_redis

# ── TTL Constants ─────────────────────────────────────────────────────────────
USER_PROFILE_TTL = 300
FRIENDS_LIST_TTL = 120
NOTIFICATIONS_TTL = 60
CHAT_LIST_TTL = 30

T = TypeVar("T")


class CacheService:
    """Small cache wrapper with Redis-backed storage and in-memory fallback."""

    def __init__(self, default_ttl: int = 300) -> None:
        self.default_ttl = default_ttl
        self._memory_store: dict[str, tuple[Any, float]] = {}

    # ── Core operations ───────────────────────────────────────────────────────

    async def get(self, key: str) -> Any | None:
        try:
            redis_client = await get_redis()
            value = await redis_client.get(key)
            if value is not None:
                try:
                    return json.loads(value)
                except (TypeError, ValueError):
                    return value
        except Exception:
            pass

        entry = self._memory_store.get(key)
        if not entry:
            return None

        value, expires_at = entry
        if expires_at <= time.time():
            self._memory_store.pop(key, None)
            return None

        return value

    async def set(self, key: str, value: Any, ttl: int | None = None) -> bool:
        ttl = ttl if ttl is not None else self.default_ttl
        try:
            redis_client = await get_redis()
            payload = json.dumps(value, default=str)
            await redis_client.set(key, payload, ex=ttl)
            return True
        except Exception:
            self._memory_store[key] = (value, time.time() + ttl)
            return False

    async def delete(self, key: str) -> bool:
        try:
            redis_client = await get_redis()
            deleted = await redis_client.delete(key)
            if deleted:
                self._memory_store.pop(key, None)
                return True
        except Exception:
            pass

        deleted = key in self._memory_store
        if deleted:
            self._memory_store.pop(key, None)
        return deleted

    async def clear_prefix(self, prefix: str) -> int:
        count = 0
        try:
            redis_client = await get_redis()
            keys = await redis_client.keys(f"{prefix}*")
            if keys:
                str_keys = [k.decode("utf-8") if isinstance(k, bytes) else str(k) for k in keys]
                await redis_client.delete(*str_keys)
                for k in str_keys:
                    self._memory_store.pop(k, None)
                count = len(keys)
        except Exception:
            pass

        mem_keys = [k for k in self._memory_store.keys() if k.startswith(prefix)]
        for k in mem_keys:
            self._memory_store.pop(k, None)
            count += 1
        return count

    async def get_or_set(
        self,
        key: str,
        factory: Callable,
        ttl: int | None = None,
    ) -> Any:
        """Return cached value; if missing call factory(), cache, and return."""
        cached = await self.get(key)
        if cached is not None:
            return cached
        value = await factory()
        if value is not None:
            await self.set(key, value, ttl)
        return value

    async def invalidate_user_cache(self, user_id: str) -> None:
        """Bust all per-user cache entries (profile, friends list, etc.)."""
        await self.clear_prefix(f"user:profile:{user_id}")
        await self.clear_prefix(f"user:friends:{user_id}")
        await self.clear_prefix(f"user:pending_requests:{user_id}")
        await self.clear_prefix(f"user:chats:{user_id}")
        await self.clear_prefix(f"user:notifications:{user_id}")



    # ── Rate-limiting (Redis sliding window) ─────────────────────────────────

    async def check_rate_limit(
        self,
        key: str,
        max_requests: int,
        window_seconds: int,
    ) -> tuple[bool, int]:
        """
        Sliding-window rate limiter.
        Returns (allowed: bool, remaining: int).
        """
        try:
            redis_client = await get_redis()
            now = time.time()
            window_start = now - window_seconds

            pipe = redis_client.pipeline()
            pipe.zremrangebyscore(key, 0, window_start)
            pipe.zadd(key, {str(now): now})
            pipe.zcard(key)
            pipe.expire(key, window_seconds)
            results = await pipe.execute()

            count = results[2]
            allowed = count <= max_requests
            remaining = max(0, max_requests - count)
            return allowed, remaining
        except Exception:
            # Redis unavailable — fail open
            return True, max_requests


cache_service = CacheService()
