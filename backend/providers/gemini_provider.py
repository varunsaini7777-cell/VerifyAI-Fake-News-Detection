"""
Gemini Provider — Google Gemini 1.5 Flash (Free Tier)

Free tier: 1,000,000 tokens/day, 15 requests/minute.
Used as secondary fallback after Groq.

Get your free key at: https://aistudio.google.com
"""

import os
import json
import logging

from backend.providers.base import LLMProvider, FACT_CHECK_PROMPT, format_evidence

logger = logging.getLogger(__name__)


class GeminiProvider(LLMProvider):
    """Google Gemini 1.5 Flash — free 1M token/day tier."""

    def __init__(self):
        self._model = None

    @property
    def name(self) -> str:
        return "gemini/gemini-1.5-flash"

    def is_available(self) -> bool:
        return bool(os.getenv("GEMINI_API_KEY", "").strip())

    def _get_model(self):
        if self._model is None:
            try:
                import google.generativeai as genai
                genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
                self._model = genai.GenerativeModel(
                    model_name="gemini-1.5-flash",
                    generation_config={
                        "temperature": 0.1,
                        "response_mime_type": "application/json",
                    },
                )
            except ImportError:
                logger.error("google-generativeai not installed. Run: pip install google-generativeai")
                raise
        return self._model

    def _call_once(self, prompt: str, temperature: float) -> dict | None:
        try:
            import google.generativeai as genai
            model = self._get_model()
            # Update temperature per call
            model._generation_config["temperature"] = temperature
            response = model.generate_content(prompt)
            raw = response.text.strip()
            # Strip markdown code fences if Gemini wraps JSON
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            return json.loads(raw)
        except Exception as exc:
            logger.warning(f"Gemini call failed: {exc}")
            return None

    def reason(self, claim: str, evidence: list[dict]) -> dict:
        evidence_text = format_evidence(evidence)
        prompt = FACT_CHECK_PROMPT.format(claim=claim, evidence_text=evidence_text)

        result_a = self._call_once(prompt, 0.1)
        result_b = self._call_once(prompt, 0.0)

        if result_a is None and result_b is None:
            return {
                "verdict": "UNVERIFIABLE", "confidence": 0,
                "reasoning": "Gemini API unavailable.",
                "cited_snippet": "", "red_flags": [],
                "llm_provider": "gemini/failed",
            }

        if result_a is None:
            result = result_b
        elif result_b is None:
            result = result_a
        else:
            v_a = result_a.get("verdict", "UNVERIFIABLE").upper()
            v_b = result_b.get("verdict", "UNVERIFIABLE").upper()
            if v_a == v_b:
                result = result_a
                result["confidence"] = (
                    float(result_a.get("confidence", 50)) +
                    float(result_b.get("confidence", 50))
                ) / 2
            else:
                logger.info(f"Gemini dual-call disagreement: {v_a} vs {v_b}")
                return {
                    "verdict": "UNVERIFIABLE", "confidence": 30,
                    "reasoning": f"Inconsistent verdicts ({v_a} vs {v_b}) — cannot reliably verify.",
                    "cited_snippet": "", "red_flags": ["Inconsistent dual-call verdicts"],
                    "llm_provider": self.name,
                }

        result["llm_provider"] = self.name
        result["verdict"] = result.get("verdict", "UNVERIFIABLE").upper()
        result["confidence"] = float(result.get("confidence", 50))
        return result
