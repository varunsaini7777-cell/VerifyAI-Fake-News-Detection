"""
Trusted Domain Registry — Source of Truth for Evidence Trust Scores

Every evidence snippet must come from a domain on this list.
Any snippet from an unknown or low-trust domain is rejected before
it reaches the LLM — preventing fake-news-as-evidence poisoning.

Trust Score:
  1.0 — International wire services / primary sources (Reuters, AP, AFP)
  0.9 — Top-tier international press
  0.8 — Major regional press / fact-checkers
  0.7 — Recognised specialist / business press
  0.6 — Minimum acceptable threshold
"""

# fmt: off
TRUSTED_DOMAINS: dict[str, float] = {
    # Wire Services (primary sources — highest trust)
    "reuters.com":          1.0,
    "apnews.com":           1.0,
    "afp.com":              1.0,

    # International Broadcast
    "bbc.com":              0.95,
    "bbc.co.uk":            0.95,
    "aljazeera.com":        0.90,
    "dw.com":               0.90,
    "france24.com":         0.88,
    "npr.org":              0.88,
    "pbs.org":              0.87,

    # Top-tier Print / Digital
    "theguardian.com":      0.90,
    "nytimes.com":          0.88,
    "washingtonpost.com":   0.87,
    "wsj.com":              0.87,
    "ft.com":               0.87,
    "economist.com":        0.87,
    "bloomberg.com":        0.86,
    "time.com":             0.84,
    "theatlantic.com":      0.83,
    "politico.com":         0.82,
    "axios.com":            0.80,

    # Fact-Checking (special — used as blacklist, high trust for debunks)
    "snopes.com":           0.95,
    "factcheck.org":        0.95,
    "politifact.com":       0.93,
    "fullfact.org":         0.92,
    "checkyourfact.com":    0.80,
    "boomlive.in":          0.80,
    "altnews.in":           0.80,
    "thequint.com":         0.75,

    # Indian Press
    "thehindu.com":         0.88,
    "ndtv.com":             0.82,
    "indiatoday.in":        0.82,
    "hindustantimes.com":   0.82,
    "timesofindia.com":     0.80,
    "indianexpress.com":    0.82,
    "livemint.com":         0.80,
    "business-standard.com":0.80,
    "financialexpress.com": 0.78,
    "scroll.in":            0.78,
    "theprint.in":          0.78,
    "thewire.in":           0.75,
    "newslaundry.com":      0.74,

    # Science / Health (for medical/science claims)
    "who.int":              0.97,
    "cdc.gov":              0.97,
    "nih.gov":              0.96,
    "nature.com":           0.94,
    "sciencemag.org":       0.93,
    "thelancet.com":        0.92,
    "bmj.com":              0.92,
    "mayoclinic.org":       0.88,
    "webmd.com":            0.75,

    # Wikipedia (entity existence only — NOT claim verification)
    "en.wikipedia.org":     0.65,

    # Google News wrapper (wraps credible publishers)
    "news.google.com":      0.70,
}
# fmt: on

# Minimum score to accept evidence
MIN_TRUST_SCORE: float = 0.60


def get_trust_score(url: str) -> float:
    """Return the trust score for a given URL. Returns 0.0 if not trusted."""
    if not url:
        return 0.0
    url_lower = url.lower()
    for domain, score in TRUSTED_DOMAINS.items():
        if domain in url_lower:
            return score
    return 0.0


def is_trusted(url: str) -> bool:
    """Quick check — is this URL from a trusted domain?"""
    return get_trust_score(url) >= MIN_TRUST_SCORE


def filter_evidence(items: list[dict]) -> list[dict]:
    """Remove any evidence items from untrusted domains and attach trust scores."""
    trusted = []
    for item in items:
        url = item.get("url", "") or item.get("link", "")
        score = get_trust_score(url)
        if score >= MIN_TRUST_SCORE:
            item["trust_score"] = score
            trusted.append(item)
    return sorted(trusted, key=lambda x: x["trust_score"], reverse=True)
