"""
Score Fusion — Layer 7

Combines signals from all layers into a single, honest final verdict.

Weights:
  LLM verdict        → 60%  (semantic reasoning over real evidence)
  Evidence volume    → 20%  (how many trusted sources agree)
  Linguistic signals → 15%  (heuristic credibility analysis)
  ML pre-filter      →  5%  (fast pattern match — weakest signal)

Citation failure → LLM weight drops to 0%, evidence takes precedence.
"""

from __future__ import annotations
from typing import Optional

# ── Verdict ordering (severity) ──────────────────────────────────
VERDICT_RANK = {
    "REAL": 1,
    "MISLEADING": 2,
    "UNVERIFIABLE": 3,
    "SATIRE": 4,
    "FAKE": 5,
}

VALID_VERDICTS = set(VERDICT_RANK.keys())

# ── Confidence thresholds ─────────────────────────────────────────
REAL_HIGH    = 75   # REAL — high confidence
REAL_MEDIUM  = 55   # REAL — medium confidence
UNVERIFIABLE = 35   # below this → FAKE


def _clamp(value: float, lo: float = 0.0, hi: float = 99.0) -> float:
    return max(lo, min(hi, value))


def _label_to_score(label: str, confidence: float) -> dict[str, float]:
    """Convert a label+confidence into a REAL/FAKE score pair."""
    label = label.upper()
    conf = _clamp(confidence)

    if label == "REAL":
        return {"REAL": conf, "FAKE": 0.0}
    if label in ("FAKE", "SATIRE"):
        return {"REAL": 0.0, "FAKE": conf}
    if label == "MISLEADING":
        # Partially real, partially fake
        return {"REAL": conf * 0.3, "FAKE": conf * 0.7}
    # UNVERIFIABLE — contribute nothing
    return {"REAL": 0.0, "FAKE": 0.0}


def _evidence_score(evidence_bundle: list[dict]) -> tuple[float, float]:
    """
    Derive a confidence signal from the evidence bundle itself.

    Returns (real_score, fake_score) based on:
    - How many trusted sources were found
    - Their average trust_score
    """
    if not evidence_bundle:
        return 0.0, 0.0

    trusted = [e for e in evidence_bundle if e.get("trust_score", 0) >= 0.6]
    count = len(trusted)

    if count == 0:
        return 0.0, 0.0

    avg_trust = sum(e.get("trust_score", 0.6) for e in trusted) / count

    # More trusted sources = higher confidence that the claim is real
    # (we only retrieve evidence that confirms or contextualizes, not fabrications)
    real_score = _clamp(avg_trust * 100 * min(count / 3, 1.0))
    return real_score, 0.0


def combine(
    llm_result: Optional[dict],
    linguistic_result: dict,
    ml_label: str,
    ml_confidence: float,
    evidence_bundle: list[dict],
    blacklist_hit: bool = False,
) -> dict:
    """
    Combine all layer signals into a final verdict.

    Args:
        llm_result:        Output from LLM reasoning engine (may be None if unavailable)
        linguistic_result: Output from linguistic analyzer {label, confidence, signals}
        ml_label:          Pre-filter label (REAL/FAKE)
        ml_confidence:     Pre-filter confidence (0–99)
        evidence_bundle:   Retrieved evidence items
        blacklist_hit:     True if Snopes/FactCheck matched this claim

    Returns:
        Final result dict with verdict, confidence, reasoning, sources, signals.
    """

    # ── Instant FAKE for blacklist hits ───────────────────────────
    if blacklist_hit:
        return {
            "verdict": "FAKE",
            "confidence": 97,
            "reasoning": "This claim has been debunked by a trusted fact-checking organization (Snopes / FactCheck.org).",
            "red_flags": ["Matches known debunked claim"],
            "evidence": evidence_bundle,
            "citation_verified": True,
            "fast_path": "blacklist",
        }

    # ── LLM weights (drops to 0 if citation fails) ───────────────
    llm_weight = 0.60
    if llm_result is None:
        llm_weight = 0.0
    elif not llm_result.get("citation_verified", True):
        llm_weight = 0.0

    evidence_weight  = 0.20 + (llm_weight == 0.0) * 0.40   # absorbs LLM weight if absent
    linguistic_weight = 0.15
    ml_weight         = 0.05

    # Normalize weights to sum to 1.0
    total = llm_weight + evidence_weight + linguistic_weight + ml_weight
    if total == 0:
        total = 1.0

    # ── Per-layer scores ─────────────────────────────────────────
    scores = {"REAL": 0.0, "FAKE": 0.0}

    # LLM
    if llm_result and llm_weight > 0:
        llm_label = llm_result.get("verdict", "UNVERIFIABLE").upper()
        llm_conf  = float(llm_result.get("confidence", 50))
        llm_s     = _label_to_score(llm_label, llm_conf)
        scores["REAL"] += llm_s["REAL"] * llm_weight / total
        scores["FAKE"] += llm_s["FAKE"] * llm_weight / total

    # Evidence volume
    ev_real, ev_fake = _evidence_score(evidence_bundle)
    scores["REAL"] += ev_real * evidence_weight / total
    scores["FAKE"] += ev_fake * evidence_weight / total

    # Linguistic
    ling_label = linguistic_result.get("label", "REAL")
    ling_conf  = float(linguistic_result.get("confidence", 60))
    ling_s     = _label_to_score(ling_label, ling_conf)
    scores["REAL"] += ling_s["REAL"] * linguistic_weight / total
    scores["FAKE"] += ling_s["FAKE"] * linguistic_weight / total

    # ML
    ml_s = _label_to_score(ml_label, ml_confidence)
    scores["REAL"] += ml_s["REAL"] * ml_weight / total
    scores["FAKE"] += ml_s["FAKE"] * ml_weight / total

    # ── Determine final verdict ───────────────────────────────────
    real_score = _clamp(scores["REAL"])
    fake_score = _clamp(scores["FAKE"])
    dominant   = real_score if real_score >= fake_score else fake_score

    if real_score >= REAL_HIGH:
        final_verdict = "REAL"
        final_conf    = real_score
    elif real_score >= REAL_MEDIUM:
        final_verdict = "REAL"
        final_conf    = real_score
    elif fake_score >= REAL_MEDIUM:
        final_verdict = "FAKE"
        final_conf    = fake_score
    elif dominant < UNVERIFIABLE:
        final_verdict = "UNVERIFIABLE"
        final_conf    = max(20, dominant)
    else:
        final_verdict = "UNVERIFIABLE"
        final_conf    = dominant

    # Override: if LLM says MISLEADING / SATIRE, respect that
    if llm_result and llm_weight > 0:
        llm_v = llm_result.get("verdict", "").upper()
        if llm_v in ("MISLEADING", "SATIRE"):
            final_verdict = llm_v
            final_conf    = float(llm_result.get("confidence", 60))

    # ── Build signals list ────────────────────────────────────────
    signals = list(linguistic_result.get("signals", []))
    if llm_result:
        signals += llm_result.get("red_flags", [])
    signals.append(f"ML pre-filter: {ml_label} ({ml_confidence:.0f}%)")
    if not evidence_bundle:
        signals.append("No evidence retrieved from trusted sources")

    return {
        "verdict": final_verdict,
        "confidence": round(_clamp(final_conf), 1),
        "reasoning": (
            llm_result.get("reasoning", "")
            if llm_result
            else "LLM unavailable — verdict based on evidence volume and linguistic analysis."
        ),
        "red_flags": (llm_result or {}).get("red_flags", []),
        "evidence": evidence_bundle,
        "citation_verified": (llm_result or {}).get("citation_verified", False),
        "signals": signals,
        "llm_provider": (llm_result or {}).get("llm_provider", "none"),
        "score_breakdown": {
            "real": round(real_score, 2),
            "fake": round(fake_score, 2),
            "llm_weight_used": round(llm_weight / total, 2),
        },
    }
