"""
Provider Factory — Auto-selects the best available LLM provider.

Priority chain:
  1. Groq  (fastest, free, if GROQ_API_KEY set)
  2. Gemini (1M tokens/day free, if GEMINI_API_KEY set)
  3. Ollama (local, no key needed, if running on localhost:11434)
  4. None  → LLM weight drops to 0, evidence-only mode

The factory caches the selected provider for the lifetime of the process,
but re-checks availability if the cached provider fails.
"""

import logging
import os
from typing import Optional

from backend.providers.base import LLMProvider

logger = logging.getLogger(__name__)

_cached_provider: Optional[LLMProvider] = None


def get_provider(force_recheck: bool = False) -> Optional[LLMProvider]:
    """
    Return the best available LLM provider.
    Returns None if no provider is reachable.
    """
    global _cached_provider

    if _cached_provider is not None and not force_recheck:
        return _cached_provider

    _cached_provider = _select_provider()

    if _cached_provider:
        logger.info(f"LLM provider selected: {_cached_provider.name}")
    else:
        logger.warning(
            "No LLM provider available. "
            "Set GROQ_API_KEY or GEMINI_API_KEY, or run Ollama locally. "
            "Falling back to evidence-only mode."
        )

    return _cached_provider


def _select_provider() -> Optional[LLMProvider]:
    """Try each provider in priority order, return first available."""
    from backend.providers.groq_provider    import GroqProvider
    from backend.providers.gemini_provider  import GeminiProvider
    from backend.providers.ollama_provider  import OllamaProvider

    candidates = [
        GroqProvider(),
        GeminiProvider(),
        OllamaProvider(),
    ]

    for provider in candidates:
        try:
            if provider.is_available():
                return provider
        except Exception as exc:
            logger.warning(f"Provider check failed ({type(provider).__name__}): {exc}")

    return None


def provider_info() -> dict:
    """Return info about the currently selected provider (for /admin endpoint)."""
    provider = get_provider()
    if provider is None:
        return {"active": False, "name": "none", "mode": "evidence-only"}
    return {
        "active": True,
        "name": provider.name,
        "mode": "llm+evidence",
    }
