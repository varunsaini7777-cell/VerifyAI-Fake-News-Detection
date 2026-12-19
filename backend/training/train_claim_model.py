from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

# Load data
df = pd.read_csv(base / "claim_type_data.csv")

X = df["text"]
y = df["label"]

# Vectorizer
vectorizer = TfidfVectorizer(
    ngram_range=(1,2),
    stop_words="english"
)

X_vec = vectorizer.fit_transform(X)

# Model
model = LogisticRegression(max_iter=1000)
model.fit(X_vec, y)

# Save
joblib.dump(model, base / "../services/claim_type_model.pkl")
joblib.dump(vectorizer, base / "../services/claim_type_vectorizer.pkl")

print("✅ Claim type model trained & saved")
