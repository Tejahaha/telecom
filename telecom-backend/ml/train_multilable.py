import pandas as pd
import joblib
import numpy as np
import sys
import os

from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.multiclass import OneVsRestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# Add parent directory to path so we can import services
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from services.preprocessor import preprocess_text


# ── Load sentence transformer model ──────────────────────────
print("Loading sentence transformer model (all-MiniLM-L6-v2)...")
encoder = SentenceTransformer("all-MiniLM-L6-v2")

# ── Load data ────────────────────────────────────────────────
df = pd.read_csv("complaints_dataset.csv")
df["labels"] = df["labels"].apply(lambda x: x.split(","))

# ── Binarize labels ─────────────────────────────────────────
mlb = MultiLabelBinarizer()
y = mlb.fit_transform(df["labels"])

print(f"Dataset: {len(df)} samples, {len(mlb.classes_)} classes")
print(f"Classes: {list(mlb.classes_)}")

# ── Preprocess all text ──────────────────────────────────────
print("Preprocessing text...")
texts_clean = [preprocess_text(t) for t in df["text"].values]

# ── Generate semantic embeddings ─────────────────────────────
print("Generating sentence embeddings (this may take a moment)...")
embeddings = encoder.encode(texts_clean, show_progress_bar=True, batch_size=64)

# ── Train/test split ────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    embeddings, y, test_size=0.2, random_state=42
)

# ── Train classifier on embeddings ───────────────────────────
print("\nTraining multi-label classifier on semantic embeddings...")
classifier = OneVsRestClassifier(
    LogisticRegression(
        C=1.0,
        max_iter=1000,
        class_weight="balanced",
        solver="lbfgs",
    )
)
classifier.fit(X_train, y_train)

# ── Evaluate ────────────────────────────────────────────────
y_pred = classifier.predict(X_test)

print("\n" + "=" * 60)
print("CLASSIFICATION REPORT (Test Set)")
print("=" * 60)
print(classification_report(
    y_test, y_pred,
    target_names=mlb.classes_,
    zero_division=0
))

# ── Save model artifacts ────────────────────────────────────
joblib.dump(classifier, "multilabel_classifier.pkl")
joblib.dump(mlb, "label_binarizer.pkl")

print("\nClassifier saved: multilabel_classifier.pkl")
print("Label binarizer saved: label_binarizer.pkl")

# ── Sanity check with real-world examples ────────────────────
print("\n" + "=" * 60)
print("SANITY CHECK — Real-World Complaints")
print("=" * 60)

test_complaints = [
    "the bills ... i overpaid... please refund",
    "sim not activated yet, please help me out",
    "my internet is super slow and pages won't load",
    "call keeps dropping every 2 minutes",
    "no signal in my area since yesterday",
    "overcharged on my bill and sim not working",
    "network slow, sim trash .. help",
    "this is unacceptable, browsing is extremely slow. Also Sim not working properly",
    "browsing is extremely slow. Also Sim delay in network",
    "data not working properly",
    "SIM card not working",
    "wtf is this service, call cuts every time",
]

for complaint in test_complaints:
    cleaned = preprocess_text(complaint)
    emb = encoder.encode([cleaned])
    
    # Predict
    prediction = classifier.predict(emb)
    labels = mlb.inverse_transform(prediction)
    
    # Get confidence scores
    proba = classifier.predict_proba(emb)[0]
    confidences = {
        mlb.classes_[i]: round(float(proba[i]), 3)
        for i in range(len(mlb.classes_))
    }

    predicted = list(labels[0]) if labels[0] else ["General"]
    print(f"\n  Input:       {complaint}")
    print(f"  Predicted:   {predicted}")
    print(f"  Confidences: {confidences}")
