"""
Evidence Retriever — Layer 4

Async parallel fetch from all trusted evidence sources.
Applies trusted-domain whitelist — only accepts snippets from BBC, Reuters, AP, etc.

Hard 3-second timeout — partial results returned rather than failing outright.
"""

from __future__ import annotations
import asyncio
import logging
from typing import Optional

from backend.sources.source_registry import fetch_all_sources
from backend.sources.factcheck_org import check_blacklist as factcheck_blacklist
from backend.sources.snopes import check_blacklist as snopes_blacklist

logger = logging.getLogger(__name__)


async def retrieve_evidence(claim: str) -> dict:
    """
    Fetch evidence for a claim from all registered sources in parallel.

    Returns:
        {
            "bundle":         list of EvidenceItems (dicts),
            "blacklist_hit":  bool,
            "blacklist_url":  str | None,
            "sources_checked": list of source names,
        }
    """
    results: dict = {
        "bundle": [],
        "blacklist_hit": False,
        "blacklist_url": None,
        "sources_checked": [],
    }

    try:
        # Run evidence sources + blacklist checks in parallel, timeout = 3s
        tasks = [
            fetch_all_sources(claim),
            _check_blacklists(claim),
        ]
        done, pending = await asyncio.wait(
            [asyncio.ensure_future(t) for t in tasks],
            timeout=3.0,
        )
        for fut in pending:
            fut.cancel()
            logger.warning("Evidence fetch timed out — using partial results")

        for fut in done:
            try:
                res = fut.result()
            except Exception as exc:
                logger.warning(f"Evidence source error: {exc}")
                continue

            if isinstance(res, dict) and "bundle" in res:
                results["bundle"].extend(res.get("bundle", []))
                results["sources_checked"].extend(res.get("sources", []))

            if isinstance(res, dict) and res.get("blacklist_hit"):
                results["blacklist_hit"] = True
                results["blacklist_url"] = res.get("url")

    except Exception as exc:
        logger.error(f"retrieve_evidence failed: {exc}", exc_info=True)

    # Sort bundle by trust score desc
    results["bundle"].sort(key=lambda x: x.get("trust_score", 0), reverse=True)

    # Cap to top 8 items for LLM context budget
    results["bundle"] = results["bundle"][:8]

    return results


async def _check_blacklists(claim: str) -> dict:
    """Run Snopes + FactCheck blacklist checks (both sync — run in executor)."""
    loop = asyncio.get_event_loop()
    try:
        fc   = await loop.run_in_executor(None, factcheck_blacklist, claim)
        snp  = await loop.run_in_executor(None, snopes_blacklist, claim)
        if fc.get("hit"):
            return {"blacklist_hit": True, "url": fc.get("url")}
        if snp.get("hit"):
            return {"blacklist_hit": True, "url": snp.get("url")}
    except Exception as exc:
        logger.warning(f"Blacklist check error: {exc}")
    return {"blacklist_hit": False, "url": None}


def retrieve_evidence_sync(claim: str) -> dict:
    """
    Synchronous wrapper — for Flask routes that can't run async directly.
    Creates a new event loop if needed.
    """
    try:
        loop = asyncio.get_event_loop()
        if loop.is_closed():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        return loop.run_until_complete(retrieve_evidence(claim))
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop.run_until_complete(retrieve_evidence(claim))
