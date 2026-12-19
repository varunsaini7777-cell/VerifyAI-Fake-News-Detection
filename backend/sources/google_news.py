"""
Google News RSS Evidence Source

Searches Google News RSS for the claim and returns trusted-domain snippets.
The trusted-domain whitelist is applied BEFORE any snippet reaches the LLM.

Key improvements over the old verify_service:
  - Domain whitelist enforced per entry
  - Trust scores attached to each item
  - Returns EvidenceItem dicts (normalized format)
  - No verdict logic here — pure evidence retrieval
"""

import re
import logging
import feedparser
from urllib.parse import quote_plus
from typing import List

from backend.sources.trusted_domains import filter_evidence, is_trusted

logger = logging.getLogger(__name__)

RSS_URLS = [
    "https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en",
    "https://news.google.com/rss/search?q={q}&hl=en&gl=US&ceid=US:en",
]
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; VerifyAI/2.0)"}


def _clean_query(text: str, max_words: int = 9) -> str:
    cleaned = re.sub(r'[\"\'():!?]', " ", text).strip()
    return " ".join(cleaned.split()[:max_words])


def _fetch_rss(query: str, max_entries: int = 10) -> list[dict]:
    """Fetch raw RSS entries from Google News."""
    encoded = quote_plus(query)
    for url_template in RSS_URLS:
        try:
            url  = url_template.format(q=encoded)
            feed = feedparser.parse(url, request_headers=HEADERS)
            if feed.entries:
                return [
                    {
                        "title":   e.get("title", ""),
                        "url":     e.get("link", ""),
                        "snippet": e.get("summary", "")[:400],
                        "source":  e.get("source", {}).get("title", "Google News"),
                    }
                    for e in feed.entries[:max_entries]
                ]
        except Exception as exc:
            logger.warning(f"Google News RSS error: {exc}")
    return []


def fetch(claim: str) -> dict:
    """
    Fetch Google News RSS evidence for the claim.

    Returns:
        {
            "source": "google_news",
            "bundle": [EvidenceItem, ...],   ← trusted-domain filtered
            "sources": ["Google News"],
        }
    """
    query  = _clean_query(claim, max_words=9)
    raw    = _fetch_rss(query)

    # Apply trusted-domain filter — untrusted sources are dropped
    trusted = filter_evidence(raw)

    if not trusted:
        logger.info(f"Google News: no trusted-domain results for: {query[:60]}")

    return {
        "source": "google_news",
        "bundle": trusted,
        "sources": ["Google News"],
    }
