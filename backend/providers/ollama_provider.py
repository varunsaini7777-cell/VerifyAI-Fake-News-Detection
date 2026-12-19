"""
Ollama Provider — Local LLM (No API Key, Privacy-Safe)

Ollama runs models locally. No data leaves your machine.
Perfect for: offline use, privacy-sensitive deployments, rate-limit relief.

Setup:
  1. Install Ollama: https://ollama.com
  2. Run: ollama pull llama3
  3. Start: ollama serve  (runs on localhost:11434)
"""

import json
import logging
import requests
from typing import Optional

from backend.providers.base import LLMProvider, FACT_CHECK_PROMPT, format_evidence

logger = logging.getLogger(__name__)

OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODELS   = ["llama3", "llama3.1", "mistral", "phi3"]  # try in order
OLLAMA_TIMEOUT  = 60  # local inference is slower


class OllamaProvider(LLMProvider):
    """
    Local Ollama provider — unlimited, private, no API key needed.
    Slower than cloud (8-15s on CPU) but always available if installed.
    """

    def __init__(self):
        self._available_model: Optional[str] = None

    @property
    def name(self) -> str:
        return f"ollama/{self._available_model or 'llama3'}"

    def is_available(self) -> bool:
        try:
            r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=2)
            if r.status_code == 200:
                available = {m["name"].split(":")[0] for m in r.json().get("models", [])}
                for model in OLLAMA_MODELS:
                    if model in available:
                        self._available_model = model
                        return True
            return False
        except Exception:
            return False

    def _call_once(self, prompt: str, model: str) -> Optional[dict]:
        try:
            response = requests.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={
                    "model":  model,
                    "prompt": prompt,
                    "format": "json",
                    "stream": False,
                    "options": {"temperature": 0.1, "num_predict": 800},
                },
                timeout=OLLAMA_TIMEOUT,
            )
            response.raise_for_status()
            raw = response.json().get("response", "{}").strip()
            return json.loads(raw)
        except json.JSONDecodeError:
            logger.warning(f"Ollama returned invalid JSON from {model}")
            return None
        except Exception as exc:
            logger.warning(f"Ollama call failed: {exc}")
            return None

    def reason(self, claim: str, evidence: list[dict]) -> dict:
        model = self._available_model or OLLAMA_MODELS[0]
        evidence_text = format_evidence(evidence)
        prompt = FACT_CHECK_PROMPT.format(claim=claim, evidence_text=evidence_text)

        # Single call (dual-call doubles the ~10s latency — not worth it locally)
        result = self._call_once(prompt, model)

        if result is None:
            return {
                "verdict": "UNVERIFIABLE", "confidence": 0,
                "reasoning": "Local Ollama inference failed.",
                "cited_snippet": "", "red_flags": [],
                "llm_provider": f"ollama/{model}/failed",
            }

        result["llm_provider"] = self.name
        result["verdict"]      = result.get("verdict", "UNVERIFIABLE").upper()
        result["confidence"]   = float(result.get("confidence", 50))
        return result
