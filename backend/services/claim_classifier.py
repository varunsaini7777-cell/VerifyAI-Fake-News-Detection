import joblib
import os

BASE_DIR = os.path.dirname(__file__)

def classify_claim(text: str):
    """Load optional training outputs only when this legacy helper is used."""
    model = joblib.load(os.path.join(BASE_DIR, "claim_type_model.pkl"))
    vectorizer = joblib.load(os.path.join(BASE_DIR, "claim_type_vectorizer.pkl"))
    X = vectorizer.transform([text])
    probs = model.predict_proba(X)[0]
    label = model.classes_[probs.argmax()]
    confidence = probs.max()

    return label, round(confidence * 100, 2)
