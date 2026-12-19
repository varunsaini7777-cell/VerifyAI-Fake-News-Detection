"""
Linguistic analysis service for claim credibility signals.
Analyzes text patterns, sentiment, and linguistic markers.
Note: This is heuristic-based local analysis (NOT a real LLM).
"""

import re

# Words associated with clearly fake/sensational content (narrow list)
SENSATIONAL_WORDS = [
    "you won't believe", "hidden truth", "they don't want you to know",
    "miracle cure", "doctors hate this", "mainstream media won't tell",
    "wake up sheeple", "deep state", "illuminati", "new world order",
    "what they're hiding", "banned video", "share before deleted",
]

# Known false claims
KNOWN_FALSE_CLAIMS = [
    "earth is flat", "5g causes covid", "vaccines cause autism",
    "humans live forever", "moon landing was fake", "covid is a hoax",
    "bill gates microchip", "chemtrails", "hollow earth",
    "qanon", "lizard people",
]

# Indicators of credible/factual claims — expanded for real news coverage
CREDIBILITY_SIGNALS = [
    # Source attribution
    "according to", "told reporters", "said in a statement", "confirmed by",
    "report shows", "data indicates", "survey by", "published in",
    "officially confirmed", "press conference", "announced that",
    # Official/government context
    "government official", "government said", "ministry of", "minister said",
    "prime minister", "president said", "official said", "spokesperson",
    "department of", "foreign ministry", "state department", "white house",
    # Geopolitical / trade / business news (often flagged wrongly by ML)
    "import", "export", "sanction", "waiver", "bilateral", "trade deal",
    "agreement", "diplomatic", "embassy", "coalition", "alliance",
    "oil imports", "russian oil", "crude oil", "barrel", "opec",
    # Media/journalistic language
    "according to sources", "exclusive report", "investigation reveals",
    "cited by", "quoting", "interview with", "statement issued",
]

# Vague or non-factual patterns
VAGUE_PATTERNS = [
    r"\b(might|could|may|possibly|perhaps|allegedly)\b",
    r"\b(they say|people say|rumor|apparently)\b",
    r"\b(some experts|many believe)\b",
]


def analyze_text(text: str) -> dict:
    """
    Analyze text for linguistic credibility signals.
    Returns a dict with label, confidence, and signals found.
    """
    t_lower = text.lower()
    signals = []
    score = 0  # positive = REAL, negative = FAKE

    # Check known false claims
    for claim in KNOWN_FALSE_CLAIMS:
        if claim in t_lower:
            return {
                "label": "FAKE",
                "confidence": 90.0,
                "signals": [f"Known false claim detected: '{claim}'"],
            }

    # Sensational language
    found_sensational = [w for w in SENSATIONAL_WORDS if w in t_lower]
    if found_sensational:
        count = len(found_sensational)
        penalty = min(count * 8, 30)
        score -= penalty
        signals.append(f"Sensational language detected ({count} markers)")

    # Credibility signals
    found_credible = [s for s in CREDIBILITY_SIGNALS if s in t_lower]
    if found_credible:
        bonus = min(len(found_credible) * 10, 35)  # 10 pts each, max 35
        score += bonus
        signals.append(f"Credibility markers present ({len(found_credible)} found: {', '.join(found_credible[:3])})")

    # Vague patterns
    vague_hits = sum(1 for p in VAGUE_PATTERNS if re.search(p, t_lower))
    if vague_hits:
        score -= vague_hits * 4
        signals.append(f"Vague/speculative language ({vague_hits} pattern(s))")

    # Excessive capitalization (shouting) — only penalise strong cases
    caps_ratio = sum(1 for c in text if c.isupper()) / max(len(text), 1)
    if caps_ratio > 0.4:
        score -= 12
        signals.append("Excessive capitalization detected")

    # Multiple exclamation marks
    if text.count("!") > 3:
        score -= 8
        signals.append("Excessive exclamation marks")

    # Has specific numbers/dates (more factual)
    if re.search(r"\b\d{4}\b|\b\d+%\b|\$\d+", text):
        score += 8
        signals.append("Contains specific figures/dates")

    # Quoted attribution pattern (e.g. "Official: ..." or "says report")
    if re.search(r":\s*['\"]|says |told |on\s+[A-Z]", text):
        score += 6
        signals.append("Journalistic attribution pattern")

    # Very short text — less analyzable
    if len(text.split()) < 10:
        signals.append("Text too short for strong analysis")

    # Determine label — default lean = REAL (most submitted text is real news)
    base_confidence = 60.0
    if score > 0:
        label = "REAL"
        confidence = min(base_confidence + score, 85.0)
    elif score < -20:   # stricter threshold to label as FAKE
        label = "FAKE"
        confidence = min(base_confidence + abs(score), 85.0)
    else:
        label = "REAL"
        confidence = base_confidence

    return {
        "label": label,
        "confidence": round(float(confidence), 2),
        "signals": signals,
    }


def get_label_and_confidence(text: str):
    """Simple interface: returns (label, confidence) matching old llm_reasoner API."""
    result = analyze_text(text)
    return result["label"], result["confidence"]
