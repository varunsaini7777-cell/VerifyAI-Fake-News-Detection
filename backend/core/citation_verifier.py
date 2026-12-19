"""
Citation Verifier — Hallucination Guard

The LLM must quote an exact (or near-exact) snippet from the evidence bundle
when it explains its verdict. This module verifies that quote exists.

If the LLM cannot back its reasoning with real evidence text, its verdict
is discarded and we fall back to evidence-only scoring.

This is the primary defense against LLM hallucination.
"""

import re
from difflib import SequenceMatcher
from typing import Optional


# Minimum similarity ratio for a "near-verbatim" match
SIMILARITY_THRESHOLD = 0.75

# Minimum length of a cited snippet to be worth verifying
MIN_CITATION_LENGTH = 20


def _normalize(text: str) -> str:
    """Lowercase, collapse whitespace, strip punctuation for comparison."""
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _similarity(a: str, b: str) -> float:
    """SequenceMatcher ratio between two strings."""
    return SequenceMatcher(None, a, b).ratio()


def _snippet_matches_any(cited: str, evidence_bundle: list[dict]) -> bool:
    """
    Check if `cited` appears verbatim or near-verbatim in any evidence snippet.

    Evidence bundle items are expected to have a 'snippet' key.
    """
    cited_norm = _normalize(cited)
    if len(cited_norm) < MIN_CITATION_LENGTH:
        # Too short to be meaningful — don't trust it, but don't hard-fail
        return False

    for item in evidence_bundle:
        snippet = item.get("snippet", "") or ""
        source = item.get("source", "")
        snippet_norm = _normalize(snippet)

        # Direct substring check (fast path)
        if cited_norm in snippet_norm:
            return True

        # Sliding window similarity for near-verbatim matches
        # Compare cited against every window of same length in snippet
        cited_len = len(cited_norm.split())
        snippet_words = snippet_norm.split()

        if len(snippet_words) >= cited_len:
            for i in range(len(snippet_words) - cited_len + 1):
                window = " ".join(snippet_words[i : i + cited_len])
                if _similarity(cited_norm, window) >= SIMILARITY_THRESHOLD:
                    return True

    return False


def verify_citation(llm_output: dict, evidence_bundle: list[dict]) -> dict:
    """
    Validate the LLM's cited_snippet against the real evidence bundle.

    Args:
        llm_output: dict with keys: verdict, confidence, reasoning, cited_snippet, red_flags
        evidence_bundle: list of {source, url, snippet, trust_score}

    Returns:
        Updated llm_output dict with 'citation_verified' bool added.
        If citation fails, verdict is set to UNVERIFIABLE and confidence drops.
    """
    cited = llm_output.get("cited_snippet", "") or ""
    result = dict(llm_output)

    # No citation provided — treat as unverified
    if not cited or len(cited.strip()) < MIN_CITATION_LENGTH:
        result["citation_verified"] = False
        result["citation_note"] = "LLM provided no verifiable citation"
        # Downgrade confidence but keep verdict (it may still be directionally correct)
        result["confidence"] = max(result.get("confidence", 0) * 0.5, 20)
        if result.get("verdict") not in ("UNVERIFIABLE", "FAKE"):
            result["verdict"] = "UNVERIFIABLE"
        return result

    # Verify citation exists in evidence
    if _snippet_matches_any(cited, evidence_bundle):
        result["citation_verified"] = True
        result["citation_note"] = "Citation verified against evidence bundle"
    else:
        result["citation_verified"] = False
        result["citation_note"] = (
            "LLM cited text not found in evidence — possible hallucination"
        )
        # Hard downgrade — cannot trust this verdict
        result["confidence"] = 20
        result["verdict"] = "UNVERIFIABLE"
        result["red_flags"] = result.get("red_flags", []) + [
            "LLM citation could not be verified against retrieved evidence"
        ]

    return result


def extract_cited_snippet(llm_output: dict) -> Optional[str]:
    """Helper to safely extract the cited_snippet field."""
    return llm_output.get("cited_snippet") or llm_output.get("evidence_quote") or None
