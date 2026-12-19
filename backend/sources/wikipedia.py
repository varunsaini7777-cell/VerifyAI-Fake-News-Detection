"""
Wikipedia Evidence Source

Used for entity existence checks — confirms named entities are real.
NOT used to verify claims about what those entities did.

Example: "Elon Musk bought Mars" → Wikipedia confirms Elon Musk exists
         but cannot confirm or deny the claim → treated as supporting context only.

Trust score: 0.65 (lower than news outlets — encyclopedic, not breaking news)
"""

import logging
import requests
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)

WIKI_API = "https://en.wikipedia.org/api/rest_v1/page/summary/{entity}"
HEADERS  = {"User-Agent": "VerifyAI/2.0 (educational project; contact: verifyai@example.com)"}
TRUST_SCORE = 0.65


def _extract_entity(text: str) -> str:
    """Simple entity extraction — takes first 4 capitalized words."""
    import re
    words = re.findall(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3}", text)
    return words[0] if words else text[:40]


def fetch(claim: str) -> dict:
    """
    Fetch Wikipedia summary for the main entity in the claim.

    Returns:
        {"source": "wikipedia", "bundle": [EvidenceItem], "sources": ["Wikipedia"]}
    """
    entity = _extract_entity(claim)
    if not entity:
        return {"source": "wikipedia", "bundle": [], "sources": ["Wikipedia"]}

    try:
        url      = WIKI_API.format(entity=quote_plus(entity))
        response = requests.get(url, headers=HEADERS, timeout=5)

        if response.status_code != 200:
            return {"source": "wikipedia", "bundle": [], "sources": ["Wikipedia"]}

        data    = response.json()
        extract = data.get("extract", "")
        page_url= data.get("content_urls", {}).get("desktop", {}).get("page", "")

        if not extract or len(extract) < 80:
            return {"source": "wikipedia", "bundle": [], "sources": ["Wikipedia"]}

        item = {
            "source":      "Wikipedia",
            "url":         page_url or "https://en.wikipedia.org",
            "snippet":     extract[:400],
            "trust_score": TRUST_SCORE,
        }
        return {"source": "wikipedia", "bundle": [item], "sources": ["Wikipedia"]}

    except Exception as exc:
        logger.warning(f"Wikipedia fetch error: {exc}")
        return {"source": "wikipedia", "bundle": [], "sources": ["Wikipedia"]}
