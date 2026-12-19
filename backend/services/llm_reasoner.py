# backend/services/llm_reasoner.py

def llm_reason(text: str):
    """
    Temporary local reasoning fallback.
    Returns (label, confidence)
    """

    t = text.lower()

    # obvious false claims
    false_keywords = [
        "earth is flat",
        "5g causes covid",
        "humans live forever"
    ]

    for k in false_keywords:
        if k in t:
            return "FAKE", 90

    # obvious real existence claims
    if any(w in t for w in ["is alive", "exists", "currently serving"]):
        return "REAL", 80

    # neutral fallback
    return "REAL", 55
