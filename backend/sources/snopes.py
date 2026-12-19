"""
Snopes RSS — Blacklist Adapter

Same role as FactCheck — debunked-claims blacklist only.
Not a general evidence source.
"""

import logging
import feedparser
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)

SNOPES_RSS = "https://www.snopes.com/feed/"
SIMILARITY_THRESHOLD = 0.52

_cache: dict = {}
_cache_time: float = 0


def _get_entries() -> list[dict]:
    import time
    global _cache, _cache_time
    if time.time() - _cache_time < 3600 and _cache:
        return _cache.get("entries", [])
    try:
        feed = feedparser.parse(SNOPES_RSS)
        entries = [
            {
                "title":   e.get("title", ""),
                "url":     e.get("link", ""),
                "summary": e.get("summary", "")[:250],
            }
            for e in feed.entries[:50]
        ]
        _cache = {"entries": entries}
        _cache_time = time.time()
        return entries
    except Exception as exc:
        logger.warning(f"Snopes RSS error: {exc}")
        return []


def _similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def check_blacklist(claim: str) -> dict:
    """
    Check if claim matches any Snopes debunk.

    Returns:
        {"hit": bool, "url": str | None, "headline": str | None}
    """
    entries = _get_entries()
    for entry in entries:
        title = entry.get("title", "")
        if _similarity(claim, title) >= SIMILARITY_THRESHOLD:
            logger.info(f"Snopes blacklist hit: '{title}'")
            return {"hit": True, "url": entry["url"], "headline": title}
    return {"hit": False, "url": None, "headline": None}
