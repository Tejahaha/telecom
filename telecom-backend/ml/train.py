import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
import joblib

data = {
    "text": [
        "No network in my area",
        "Wrong billing amount",
        "SIM not activated",
        "Internet speed very slow",
        "Frequent call drops"
    ],
    "label": [
        "Network",
        "Billing",
        "SIM",
        "Data Speed",
        "Network"
    ]
}

df = pd.DataFrame(data)

pipeline = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("clf", LogisticRegression())
])

pipeline.fit(df["text"], df["label"])

joblib.dump(pipeline, "model.pkl")

print("Model trained and saved.")
