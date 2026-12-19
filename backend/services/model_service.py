# backend/services/model_service.py
import os
import pickle
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "model", "classifier.pkl")
VEC_PATH = os.path.join(os.path.dirname(__file__), "..", "model", "tfidf_vectorizer.pkl")

def load_model_and_vectorizer(model_path=None, vec_path=None):
    model_path = model_path or MODEL_PATH
    vec_path = vec_path or VEC_PATH

    if not os.path.exists(model_path) or not os.path.exists(vec_path):
        raise FileNotFoundError("Model or vectorizer not found. Looked for:\n"
                                f"{model_path}\n{vec_path}")

    with open(model_path, "rb") as f:
        model = pickle.load(f)

    with open(vec_path, "rb") as f:
        vectorizer = pickle.load(f)

    print("✅ Model & vectorizer loaded successfully!")
    return model, vectorizer


def predict_news(model, vectorizer, text):
    """
    Returns (label, confidence_percent)
    label -> "REAL" or "FAKE"
    confidence_percent -> 0..100 float
    """
    vect = vectorizer.transform([text])

    # get prediction label
    pred = model.predict(vect)[0]
    label = str(pred).upper()

    # confidence
    confidence = 65.0

    # prefer predict_proba
    if hasattr(model, "predict_proba"):
        try:
            proba = model.predict_proba(vect)[0]
            confidence = float(np.max(proba) * 100)
        except Exception:
            pass
    elif hasattr(model, "decision_function"):
        try:
            df = model.decision_function(vect)
            # decision_function can return scalar or array
            score = float(np.max(df))
            # map to 0..100 via sigmoid-like transform
            confidence = 1/(1 + np.exp(-score)) * 100
        except Exception:
            pass

    # clamp
    confidence = max(0.0, min(100.0, float(confidence)))
    return ("REAL" if label == "REAL" else "FAKE"), round(confidence, 2)
