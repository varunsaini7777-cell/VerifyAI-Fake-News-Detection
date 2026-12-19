"""
VerifyAI — Main Pipeline Orchestrator (The 7 Layers)

This is the brain. It coordinates every layer in the right order,
handles fallbacks at each step, and returns a structured result.

Layer 1 — Input Guard & Cache Check
Layer 2 — Fast ML Pre-Filter + Blacklist Check
Layer 3 — Atomic Claim Decomposition
Layer 4 — Parallel Evidence Retrieval (trusted-domain only)
Layer 5 — LLM Reasoning + Dual-Call Consensus + Citation Verification
Layer 6 — Linguistic Analysis
Layer 7 — Score Fusion → Final Verdict
"""

from __future__ import annotations
import logging
import time

from backend.core.claim_extractor    import extract_claims
from backend.core.evidence_retriever import retrieve_evidence_sync
from backend.core.citation_verifier  import verify_citation
from backend.core.score_fusion       import combine
from backend.providers.provider_factory import get_provider
from backend.services.cache          import get_cached_prediction, cache_prediction

from backend.ml.model_loader         import ModelLoader
from backend.services.model_service  import predict_news
from backend.services.linguistic_analyzer import analyze_text

logger = logging.getLogger(__name__)

PIPELINE_VERSION = "2.0.0"


def run(text: str) -> dict:
    """
    Full 7-layer pipeline. Always returns a result — never raises.

    Args:
        text: Raw user input (claim, headline, or article)

    Returns:
        Structured verdict dict (see _build_result for shape)
    """
    start_ms = time.time() * 1000

    # ── Layer 1: Input Guard + Cache ─────────────────────────────
    text = text.strip()

    cached = get_cached_prediction(text)
    if cached:
        cached["from_cache"] = True
        return cached

    # ── Layer 2: Fast ML Pre-Filter + Blacklist ──────────────────
    ml_label, ml_confidence = _run_ml(text)

    # Known-false-claims blacklist (from linguistic_analyzer)
    from backend.services.linguistic_analyzer import KNOWN_FALSE_CLAIMS
    text_lower = text.lower()
    for false_claim in KNOWN_FALSE_CLAIMS:
        if false_claim in text_lower:
            result = _build_result(
                verdict="FAKE",
                confidence=95,
                reasoning=f"This claim matches a known debunked statement: '{false_claim}'.",
                red_flags=["Matches known false claim"],
                evidence=[],
                signals=[f"Known false claim: {false_claim}"],
                llm_provider="blacklist",
                ml_label=ml_label,
                ml_confidence=ml_confidence,
                sources_searched=["Internal knowledge base"],
                citation_verified=True,
                fast_path="known_false",
                ms_taken=int(time.time() * 1000 - start_ms),
            )
            cache_prediction(text, result)
            return result

    # ── Layer 3: Atomic Claim Decomposition ──────────────────────
    sub_claims = extract_claims(text)
    logger.info(f"Pipeline: extracted {len(sub_claims)} sub-claim(s)")

    # Verify the FIRST (primary) sub-claim — most important for headlines
    # For long articles, the first sentence is usually the lead claim
    primary_claim = sub_claims[0]

    # ── Layer 4: Parallel Evidence Retrieval ─────────────────────
    evidence_data = retrieve_evidence_sync(primary_claim)
    evidence_bundle  = evidence_data.get("bundle", [])
    blacklist_hit    = evidence_data.get("blacklist_hit", False)
    blacklist_url    = evidence_data.get("blacklist_url")
    sources_searched = evidence_data.get("sources_checked", [])

    # Blacklist hit → instant FAKE
    if blacklist_hit:
        from backend.core.score_fusion import combine as fuse
        result = fuse(
            llm_result=None,
            linguistic_result={"label": "FAKE", "confidence": 97, "signals": []},
            ml_label="FAKE",
            ml_confidence=97,
            evidence_bundle=[{
                "source": "FactCheck / Snopes",
                "url": blacklist_url or "",
                "snippet": "This claim has been officially debunked.",
                "trust_score": 0.95,
            }],
            blacklist_hit=True,
        )
        result["sources_searched"] = sources_searched
        result["pipeline_version"] = PIPELINE_VERSION
        result["processing_ms"]    = int(time.time() * 1000 - start_ms)
        cache_prediction(text, result)
        return result

    # ── Layer 5: LLM Reasoning ───────────────────────────────────
    llm_result = None
    provider   = get_provider()

    if provider is not None:
        try:
            raw_llm   = provider.reason(primary_claim, evidence_bundle)
            llm_result = verify_citation(raw_llm, evidence_bundle)
            logger.info(
                f"LLM verdict: {llm_result.get('verdict')} "
                f"({llm_result.get('confidence')}%) "
                f"citation_verified={llm_result.get('citation_verified')}"
            )
        except Exception as exc:
            logger.error(f"LLM reasoning failed: {exc}", exc_info=True)
            llm_result = None
    else:
        logger.info("No LLM provider — evidence-only mode")

    # ── Layer 6: Linguistic Analysis ─────────────────────────────
    ling_result = analyze_text(text)

    # ── Layer 7: Score Fusion ─────────────────────────────────────
    fusion = combine(
        llm_result=llm_result,
        linguistic_result=ling_result,
        ml_label=ml_label,
        ml_confidence=ml_confidence,
        evidence_bundle=evidence_bundle,
        blacklist_hit=False,
    )

    result = _build_result(
        verdict=fusion["verdict"],
        confidence=fusion["confidence"],
        reasoning=fusion["reasoning"],
        red_flags=fusion["red_flags"],
        evidence=evidence_bundle,
        signals=fusion["signals"],
        llm_provider=fusion.get("llm_provider", "none"),
        ml_label=ml_label,
        ml_confidence=ml_confidence,
        sources_searched=sources_searched,
        citation_verified=fusion.get("citation_verified", False),
        score_breakdown=fusion.get("score_breakdown"),
        ms_taken=int(time.time() * 1000 - start_ms),
    )

    cache_prediction(text, result)
    return result


def _run_ml(text: str) -> tuple[str, float]:
    """Run the ML pre-filter — returns (label, confidence). Never raises."""
    try:
        model      = ModelLoader.load_classifier()
        vectorizer = ModelLoader.load_vectorizer()
        if model and vectorizer:
            return predict_news(model, vectorizer, text)
    except Exception as exc:
        logger.warning(f"ML pre-filter failed: {exc}")
    return "FAKE", 0.0


def _build_result(
    verdict: str,
    confidence: float,
    reasoning: str,
    red_flags: list,
    evidence: list,
    signals: list,
    llm_provider: str,
    ml_label: str,
    ml_confidence: float,
    sources_searched: list,
    citation_verified: bool,
    ms_taken: int,
    fast_path: str = None,
    score_breakdown: dict = None,
) -> dict:
    """Build the standardized API result dict."""
    return {
        "verdict":            verdict,
        "confidence":         round(float(confidence), 1),
        "reasoning":          reasoning or "",
        "red_flags":          red_flags or [],
        "evidence":           [
            {
                "source":      e.get("source", ""),
                "url":         e.get("url", ""),
                "snippet":     (e.get("snippet", "") or "")[:300],
                "trust_score": round(float(e.get("trust_score", 0)), 2),
            }
            for e in evidence
        ],
        "signals":            signals or [],
        "llm_provider":       llm_provider,
        "ml_signal":          f"{ml_label} ({ml_confidence:.0f}%)",
        "sources_searched":   sources_searched,
        "citation_verified":  citation_verified,
        "score_breakdown":    score_breakdown,
        "fast_path":          fast_path,
        "pipeline_version":   PIPELINE_VERSION,
        "processing_ms":      ms_taken,
        "from_cache":         False,
    }
