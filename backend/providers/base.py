"""
Abstract LLM Provider Interface

All LLM providers must implement this interface.
This makes it trivial to swap providers without touching the pipeline.
"""

from abc import ABC, abstractmethod
from typing import Optional


class LLMProvider(ABC):
    """Base class for all LLM provider implementations."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name (e.g. 'groq/llama-3-70b')."""

    @abstractmethod
    def is_available(self) -> bool:
        """Check if this provider is configured and reachable."""

    @abstractmethod
    def reason(self, claim: str, evidence: list[dict]) -> dict:
        """
        Run fact-checking reasoning over the claim and evidence.

        Args:
            claim:    The atomic claim to verify.
            evidence: List of {source, url, snippet, trust_score} dicts.

        Returns:
            {
                "verdict":        "REAL" | "FAKE" | "MISLEADING" | "UNVERIFIABLE" | "SATIRE",
                "confidence":     float 0–100,
                "reasoning":      str — 1-2 paragraph explanation citing evidence,
                "cited_snippet":  str — verbatim quote from evidence bundle,
                "red_flags":      list[str],
                "llm_provider":   str,
            }
        """


# ── Shared Prompt Template ─────────────────────────────────────────
FACT_CHECK_PROMPT = """You are an expert fact-checker and investigative journalist.
Analyze the claim below using ONLY the evidence provided.
Do NOT use your training knowledge. Base your verdict solely on what the evidence says.

CLAIM:
{claim}

EVIDENCE (from trusted news sources):
{evidence_text}

Respond in valid JSON with exactly these fields:
{{
  "verdict": "REAL" or "FAKE" or "MISLEADING" or "UNVERIFIABLE" or "SATIRE",
  "confidence": <integer 0-100>,
  "reasoning": "<1-2 paragraphs citing specific evidence that supports your verdict>",
  "cited_snippet": "<copy the EXACT sentence or phrase from the evidence above that best supports your verdict>",
  "red_flags": ["<specific concern 1>", "<specific concern 2>"]
}}

Verdict definitions:
- REAL: Evidence clearly supports the claim
- FAKE: Evidence directly contradicts the claim
- MISLEADING: Claim is technically true but frames it to imply something false
- UNVERIFIABLE: Evidence is insufficient to confirm or deny
- SATIRE: Claim comes from a satirical source or is clearly not factual

Rules:
- If evidence is absent or unclear, use UNVERIFIABLE — do not guess
- cited_snippet MUST be copied verbatim from the evidence above
- Keep reasoning concise and evidence-based"""


def format_evidence(evidence: list[dict]) -> str:
    """Format evidence bundle for insertion into prompt."""
    if not evidence:
        return "(No evidence retrieved from trusted sources)"
    lines = []
    for i, item in enumerate(evidence[:6], 1):
        source  = item.get("source", "Unknown")
        url     = item.get("url", "")
        snippet = item.get("snippet", "")[:300]
        lines.append(f"[{i}] Source: {source}\n    URL: {url}\n    Text: {snippet}")
    return "\n\n".join(lines)
