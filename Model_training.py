import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, classification_report
from sklearn.linear_model import PassiveAggressiveClassifier, LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
import pickle
from pathlib import Path
from config.settings import config
import json

# ==============================
# 1. Load Dataset
# ==============================
print("📂 Loading dataset...")

fake = pd.read_csv("Fake.csv")
true = pd.read_csv("True.csv")

fake["label"] = "FAKE"
true["label"] = "REAL"

data = pd.concat([fake, true]).sample(frac=1, random_state=42).reset_index(drop=True)
data = data[["text", "label"]].dropna()

X = data["text"]
y = data["label"]

print(f"✅ Dataset loaded successfully — Total samples: {len(data)}")

# ==============================
# 2. Split Data
# ==============================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# ==============================
# 3. Vectorize Text
# ==============================
vectorizer = TfidfVectorizer(stop_words="english", max_df=0.7)
tfidf_train = vectorizer.fit_transform(X_train)
tfidf_test = vectorizer.transform(X_test)

# ==============================
# 4. Train Multiple Models
# ==============================
models = {
    "PassiveAggressive": PassiveAggressiveClassifier(max_iter=50),
    "LogisticRegression": LogisticRegression(max_iter=1000),
    "NaiveBayes": MultinomialNB(),
    "RandomForest": RandomForestClassifier(n_estimators=150, random_state=42)
}

results = {}
supports_proba = {}

print("\n📊 Training Multiple Models...\n")

for name, model in models.items():
    print(f"🔹 Training {name}...")
    model.fit(tfidf_train, y_train)
    y_pred = model.predict(tfidf_test)
    acc = accuracy_score(y_test, y_pred)
    results[name] = acc
    supports_proba[name] = hasattr(model, "predict_proba")
    print(f"✅ {name}: {round(acc * 100, 2)}% accuracy | Supports proba: {supports_proba[name]}")

# ==============================
# 5. Choose Best Model That Supports Probabilities
# ==============================
valid_models = {k: v for k, v in results.items() if supports_proba[k]}
if not valid_models:
    print("⚠️ None of the models support predict_proba(). Defaulting to LogisticRegression.")
    best_model_name = "LogisticRegression"
else:
    best_model_name = max(valid_models, key=valid_models.get)

best_model = models[best_model_name]
best_accuracy = results[best_model_name]

print("\n🏆 Best Model Selected:", best_model_name)
print(f"📈 Accuracy: {round(best_accuracy * 100, 2)}%")

# ==============================
# 6. Save Model, Vectorizer, and Metadata
# ==============================
output = Path(config.MODEL_PATH)
output.mkdir(parents=True, exist_ok=True)

with open(output / "classifier.pkl", "wb") as f:
    pickle.dump(best_model, f)

with open(output / "tfidf_vectorizer.pkl", "wb") as f:
    pickle.dump(vectorizer, f)

metadata = {
    "best_model": best_model_name,
    "accuracy": round(best_accuracy * 100, 2),
    "dataset_size": len(data),
    "supports_proba": supports_proba[best_model_name],
}

with open(output / "model_info.json", "w") as f:
    json.dump(metadata, f, indent=4)

print(f"Saved model files in {output}")
print(f"🧠 Model info: {metadata}")

# ==============================
# 7. Optional: Report
# ==============================
print("\n📋 Classification Report:")
print(classification_report(y_test, best_model.predict(tfidf_test)))
