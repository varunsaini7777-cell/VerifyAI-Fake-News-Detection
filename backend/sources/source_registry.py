"""
Source Registry — Parallel Evidence Fetch Orchestrator

Coordinates all evidence sources, runs them in parallel with asyncio.gather,
and returns a normalized combined EvidenceBundle.

Each source adapter must return:
    {"source": str, "bundle": [EvidenceItem], "sources": [str]}

where EvidenceItem = {source, url, snippet, trust_score}
"""

import asyncio
import logging
from typing import List

from backend.sources import google_news, wikipedia

logger = logging.getLogger(__name__)


async def fetch_all_sources(claim: str) -> dict:
    """
    Fetch evidence from all sources in parallel.
    Returns merged, deduplicated EvidenceBundle sorted by trust_score.
    """
    loop = asyncio.get_event_loop()

    # Run all sync source fetches in thread pool (they use requests/feedparser)
    tasks = [
        loop.run_in_executor(None, google_news.fetch, claim),
        loop.run_in_executor(None, wikipedia.fetch, claim),
    ]

    results = await asyncio.gather(*tasks, return_exceptions=True)

    combined_bundle: list[dict] = []
    sources_searched: list[str] = []

    for result in results:
        if isinstance(result, Exception):
            logger.warning(f"Source fetch error: {result}")
            continue
        if isinstance(result, dict):
            combined_bundle.extend(result.get("bundle", []))
            sources_searched.extend(result.get("sources", []))

    # Deduplicate by URL
    seen_urls: set[str] = set()
    unique_bundle: list[dict] = []
    for item in combined_bundle:
        url = item.get("url", "")
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_bundle.append(item)
        elif not url:
            unique_bundle.append(item)

    # Sort by trust_score descending, cap at 8
    unique_bundle.sort(key=lambda x: x.get("trust_score", 0), reverse=True)
    unique_bundle = unique_bundle[:8]

    return {
        "bundle":  unique_bundle,
        "sources": list(set(sources_searched)),
    }
