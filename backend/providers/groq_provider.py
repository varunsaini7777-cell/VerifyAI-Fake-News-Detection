"""
Groq Provider — llama-3-70b (Free Tier)

Uses Groq's blazing-fast inference API.
Free tier: 6,000 tokens/minute — sufficient for ~7 concurrent users.
Dual-call consensus: runs at temp 0.1 and 0.0, compares verdicts.

Get your free key at: https://console.groq.com
"""

import os
import json
import logging
from typing import Optional

from backend.providers.base import LLMProvider, FACT_CHECK_PROMPT, format_evidence

logger = logging.getLogger(__name__)

# Models available on Groq free tier (best to worst)
GROQ_MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-70b-versatile",
    "llama3-70b-8192",
    "llama3-8b-8192",   # fallback if 70b quota exhausted
]


class GroqProvider(LLMProvider):
    """Groq API — llama-3-70b, fastest free LLM available."""

    def __init__(self):
        self._client = None
        self._model  = None

    @property
    def name(self) -> str:
        return f"groq/{self._model or 'llama-3-70b'}"

    def is_available(self) -> bool:
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        return bool(api_key)

    def _get_client(self):
        if self._client is None:
            try:
                from groq import Groq
                self._client = Groq(api_key=os.getenv("GROQ_API_KEY"))
                self._model  = GROQ_MODELS[0]
            except ImportError:
                logger.error("groq package not installed. Run: pip install groq")
                raise
        return self._client

    def _call_once(self, prompt: str, temperature: float) -> Optional[dict]:
        """Single LLM call — returns parsed JSON or None on failure."""
        client = self._get_client()
        for model in GROQ_MODELS:
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    response_format={"type": "json_object"},
                    temperature=temperature,
                    max_tokens=800,
                )
                self._model = model
                raw = response.choices[0].message.content
                return json.loads(raw)
            except Exception as exc:
                if "rate_limit" in str(exc).lower() or "quota" in str(exc).lower():
                    logger.warning(f"Groq rate limit on {model}, trying next")
                    continue
                logger.warning(f"Groq call failed ({model}): {exc}")
                return None
        return None

    def reason(self, claim: str, evidence: list[dict]) -> dict:
        """
        Dual-call consensus: run at temp=0.1 and temp=0.0.
        If verdicts match → confident result.
        If verdicts differ → UNVERIFIABLE.
        """
        evidence_text = format_evidence(evidence)
        prompt = FACT_CHECK_PROMPT.format(claim=claim, evidence_text=evidence_text)

        result_a = self._call_once(prompt, temperature=0.1)
        result_b = self._call_once(prompt, temperature=0.0)

        if result_a is None and result_b is None:
            return self._fallback()

        # Use whichever succeeded if one failed
        if result_a is None:
            result = result_b
        elif result_b is None:
            result = result_a
        else:
            # Both succeeded — compare verdicts
            v_a = result_a.get("verdict", "UNVERIFIABLE").upper()
            v_b = result_b.get("verdict", "UNVERIFIABLE").upper()
            if v_a == v_b:
                # Consensus — average confidence
                result = result_a
                result["confidence"] = (
                    float(result_a.get("confidence", 50)) +
                    float(result_b.get("confidence", 50))
                ) / 2
            else:
                # Disagreement → UNVERIFIABLE
                logger.info(f"Groq dual-call disagreement: {v_a} vs {v_b}")
                return {
                    "verdict": "UNVERIFIABLE",
                    "confidence": 30,
                    "reasoning": f"The model gave inconsistent verdicts ({v_a} vs {v_b}). "
                                  "This claim cannot be reliably verified by automated analysis.",
                    "cited_snippet": "",
                    "red_flags": ["Inconsistent LLM verdicts on dual-call"],
                    "llm_provider": self.name,
                }

        result["llm_provider"] = self.name
        result["verdict"] = result.get("verdict", "UNVERIFIABLE").upper()
        result["confidence"] = float(result.get("confidence", 50))
        return result

    @staticmethod
    def _fallback() -> dict:
        return {
            "verdict": "UNVERIFIABLE",
            "confidence": 0,
            "reasoning": "Groq API call failed.",
            "cited_snippet": "",
            "red_flags": [],
            "llm_provider": "groq/failed",
        }
