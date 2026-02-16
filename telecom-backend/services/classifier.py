import joblib
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from sentence_transformers import SentenceTransformer
from services.preprocessor import preprocess_text

# ── Load models ──────────────────────────────────────────────
# Sentence transformer for semantic embeddings
encoder = SentenceTransformer("all-MiniLM-L6-v2")

# Trained multi-label classifier
classifier = joblib.load("ml/multilabel_classifier.pkl")
mlb = joblib.load("ml/label_binarizer.pkl")

# Confidence threshold — labels below this are discarded
CONFIDENCE_THRESHOLD = 0.3


def predict_category(text: str):
    """
    Predict complaint categories using semantic embeddings.
    Understands meaning, not just keywords — handles slang, typos, any phrasing.
    """
    cleaned = preprocess_text(text)
    embedding = encoder.encode([cleaned])[0]

    # Get probability scores
    proba = classifier.predict_proba([embedding])[0]

    # Filter labels by confidence threshold
    confident_labels = []
    for i, score in enumerate(proba):
        if score >= CONFIDENCE_THRESHOLD:
            confident_labels.append(mlb.classes_[i])

    # Fallback: if nothing passes threshold, pick the highest scoring label
    if not confident_labels:
        best_idx = int(np.argmax(proba))
        best_score = proba[best_idx]
        if best_score >= 0.15:
            confident_labels = [mlb.classes_[best_idx]]
        else:
            confident_labels = ["General"]

    return confident_labels


def get_confidence_scores(text: str) -> dict:
    """Get confidence scores for all categories (for debugging)."""
    cleaned = preprocess_text(text)
    embedding = encoder.encode([cleaned])[0]
    proba = classifier.predict_proba([embedding])[0]
    return {
        mlb.classes_[i]: round(float(proba[i]), 4)
        for i in range(len(mlb.classes_))
    }


def get_embedding(text):
    """Generate semantic embedding for similarity comparison."""
    cleaned = preprocess_text(text)
    return encoder.encode([cleaned])[0]


def find_similar(new_embedding, stored_embeddings):
    """
    Compare embeddings using cosine similarity.
    Skips old embeddings with incompatible dimensions (e.g. old TF-IDF
    embeddings vs new sentence-transformer embeddings).
    """
    similarities = []
    expected_dim = len(new_embedding)
    for emb in stored_embeddings:
        emb_array = np.array(emb)
        # Skip embeddings from old model with different dimensions
        if emb_array.shape[0] != expected_dim:
            similarities.append(0.0)
            continue
        sim = cosine_similarity(
            [new_embedding],
            [emb_array]
        )[0][0]
        similarities.append(sim)
    return similarities
