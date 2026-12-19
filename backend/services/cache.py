"""
Caching layer for prediction results — Redis-first with in-memory fallback.

Key: SHA-256(normalized claim text)
TTL: 24 hours (86400s) — news doesn't change that fast, and repeat queries
     (e.g. 100 users checking the same viral headline) return instantly.

Falls back to the original in-memory dict if Redis isn't running —
so the app works out of the box without any Redis setup.
"""

import os
import json
import hashlib
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

REDIS_TTL = 86400  # 24 hours


# ── Redis client (optional) ───────────────────────────────────────
def _get_redis():
    """Return a Redis client or None if unavailable."""
    try:
        import redis
        r = redis.Redis.from_url(
            os.getenv("REDIS_URL", "redis://localhost:6379/0"),
            decode_responses=True,
            socket_connect_timeout=1,
        )
        r.ping()  # fail fast if not running
        return r
    except Exception:
        return None


_redis_client = None
_redis_checked = False


def _redis():
    global _redis_client, _redis_checked
    if not _redis_checked:
        _redis_client = _get_redis()
        _redis_checked = True
        if _redis_client:
            logger.info("Cache: Redis connected ✓")
        else:
            logger.info("Cache: Redis unavailable — using in-memory fallback")
    return _redis_client


def _make_key(text: str) -> str:
    """SHA-256 hash of normalized text."""
    normalized = text.strip().lower()
    return "predict:v2:" + hashlib.sha256(normalized.encode()).hexdigest()


# ── In-memory fallback ────────────────────────────────────────────
class _MemoryCache:
    def __init__(self, ttl_seconds: int = 3600):
        self.ttl = timedelta(seconds=ttl_seconds)
        self._store: Dict[str, Dict] = {}

    def get(self, key: str) -> Optional[dict]:
        entry = self._store.get(key)
        if entry is None:
            return None
        if datetime.now() > entry["expires_at"]:
            del self._store[key]
            return None
        return entry["data"]

    def set(self, key: str, value: dict) -> None:
        self._store[key] = {
            "data":       value,
            "expires_at": datetime.now() + self.ttl,
        }

    def size(self) -> int:
        return len(self._store)


_mem_cache = _MemoryCache(ttl_seconds=3600)


# ── Public API ────────────────────────────────────────────────────
def get_cached_prediction(text: str) -> Optional[Dict[str, Any]]:
    """Return cached prediction dict or None."""
    key = _make_key(text)
    r = _redis()
    if r:
        try:
            val = r.get(key)
            if val:
                return json.loads(val)
        except Exception as exc:
            logger.warning(f"Redis GET error: {exc}")
    # Fallback to memory
    return _mem_cache.get(key)


def cache_prediction(text: str, result: Dict[str, Any]) -> None:
    """Store prediction result in cache."""
    key = _make_key(text)
    r = _redis()
    if r:
        try:
            r.setex(key, REDIS_TTL, json.dumps(result, default=str))
            return
        except Exception as exc:
            logger.warning(f"Redis SET error: {exc}")
    # Fallback to memory
    _mem_cache.set(key, result)


def clear_cache() -> None:
    """Clear all entries (memory only — Redis TTL handles itself)."""
    _mem_cache._store.clear()


def cache_stats() -> Dict[str, Any]:
    """Return cache stats for the /health endpoint."""
    r = _redis()
    return {
        "backend":       "redis" if r else "memory",
        "memory_entries": _mem_cache.size(),
        "redis_ok":       r is not None,
    }
