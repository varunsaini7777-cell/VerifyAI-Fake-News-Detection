"""
FactCheck.org RSS — Blacklist Adapter

FactCheck.org is used ONLY as a debunked-claims blacklist.
It is NOT a general evidence source for unknown claims.

If a claim matches a known FactCheck.org debunk → instant FAKE verdict.
Results are cached in Redis (1 hour TTL) to avoid rate limits.
"""

import logging
import feedparser
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)

FACTCHECK_RSS = "https://www.factcheck.org/feed/"
SIMILARITY_THRESHOLD = 0.55  # Lower = broader matching, higher = stricter

_cache: dict = {}  # simple in-memory cache for RSS entries (refreshed every 60 minutes)
_cache_time: float = 0


def _get_entries() -> list[dict]:
    """Fetch and lightly cache FactCheck.org RSS entries."""
    import time
    global _cache, _cache_time

    if time.time() - _cache_time < 3600 and _cache:
        return _cache.get("entries", [])

    try:
        feed = feedparser.parse(FACTCHECK_RSS)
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
        logger.warning(f"FactCheck.org RSS error: {exc}")
        return []


def _similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def check_blacklist(claim: str) -> dict:
    """
    Check if claim matches any known FactCheck.org debunk.

    Returns:
        {"hit": bool, "url": str | None, "headline": str | None}
    """
    entries = _get_entries()
    claim_lower = claim.lower()

    for entry in entries:
        title = entry.get("title", "")
        sim   = _similarity(claim_lower, title.lower())
        if sim >= SIMILARITY_THRESHOLD:
            logger.info(f"FactCheck blacklist hit: '{title}' ({sim:.2f})")
            return {"hit": True, "url": entry["url"], "headline": title}

    return {"hit": False, "url": None, "headline": None}
