"""
Layer 3 — Atomic Claim Decomposer

Breaks compound claims into individual verifiable sub-claims so each
part is checked independently.

This prevents gaming: "X is true AND Y is false" would pass if only X
is checked. Here we split it into [X, Y] and verify both.

No external dependencies — pure Python regex + sentence splitting.
"""

import re
from typing import List


# Conjunctions that clearly join two independent factual claims
SPLIT_PATTERNS = [
    r"\band\b",
    r"\bbut\b",
    r"\bwhile\b",
    r"\balso\b",
    r"\badditionally\b",
    r"\bfurthermore\b",
    r"\bmoreover\b",
    r"\bhowever\b",
    r"\bwhereas\b",
    r"\bat the same time\b",
]

# Compiled regex: split on " and " / " but " etc. that separate clauses
_SPLIT_RE = re.compile(
    r"(?<=[^,])\s+(?:" + "|".join(SPLIT_PATTERNS) + r")\s+",
    re.IGNORECASE,
)

# Sentence boundary splitter — full stop / exclamation / question
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip(" .!?,;")


def _is_meaningful(text: str) -> bool:
    """Filter out fragments that are too short to be standalone claims."""
    words = text.split()
    return len(words) >= 5


def extract_claims(text: str) -> List[str]:
    """
    Extract atomic, verifiable sub-claims from input text.

    Short input  (<= 20 words): treated as a single headline claim.
    Medium input (21-60 words): split on conjunctions.
    Long input   (> 60 words):  split into sentences, take top 5.

    Returns a deduplicated list of claim strings.
    """
    text = text.strip()
    word_count = len(text.split())

    # --- Headline — treat as-is ---
    if word_count <= 20:
        return [text]

    # --- Long article — sentence-level splitting, take first 5 sentences ---
    if word_count > 60:
        sentences = _SENTENCE_RE.split(text)
        meaningful = [s for s in sentences if _is_meaningful(_clean(s))]
        return [_clean(s) for s in meaningful[:5]] or [text]

    # --- Medium — conjunction splitting ---
    parts = _SPLIT_RE.split(text)
    meaningful = [_clean(p) for p in parts if _is_meaningful(_clean(p))]

    if not meaningful:
        return [text]

    # Deduplicate while preserving order
    seen = set()
    unique = []
    for claim in meaningful:
        key = claim.lower()
        if key not in seen:
            seen.add(key)
            unique.append(claim)

    return unique


def main():
    """Quick smoke-test."""
    samples = [
        "Elon Musk bought Twitter",
        "Modi announced new policy and India banned Chinese apps while the stock market crashed",
        (
            "The government released a report showing GDP growth of 7.2%. "
            "Analysts said the figure was revised upward. "
            "Opposition leaders disputed the data and called for an audit."
        ),
    ]
    for s in samples:
        print(f"\nInput ({len(s.split())} words): {s[:80]}...")
        for i, c in enumerate(extract_claims(s), 1):
            print(f"  [{i}] {c}")


if __name__ == "__main__":
    main()
