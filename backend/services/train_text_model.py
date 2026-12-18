
import pandas as pd

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# 1. Load participant-level text data
participants = [
    303, 304, 305, 310, 312, 313,
    319, 320, 321, 325, 330, 338
]

texts = []

for pid in participants:
    file_path = Path(
        f"datasets/processed/daic_{pid}_cleaned_transcript.csv"
    )

    df = pd.read_csv(file_path)
    combined_text = " ".join(
        df["cleaned_text"].fillna("").astype(str)
    )
    texts.append(combined_text)

labels_df = pd.read_csv(
    "datasets/processed/daic_text_participant_dataset_v2.csv"
)

labels = labels_df.set_index("Participant_ID").loc[
    participants, "PHQ8_Binary"
].values

# 2. Build leakage-safe pipeline
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            max_features=100,
            ngram_range=(1, 2),
            stop_words="english"
        )
    ),
    (
        "classifier",
        LogisticRegression(
            class_weight="balanced",
            max_iter=1000,
            random_state=42
        )
    )
])

# 3. Leave-one-participant-out evaluation
cv = LeaveOneOut()

predictions = cross_val_predict(
    model,
    texts,
    labels,
    cv=cv
)

# 4. Evaluation
print("INNERLENS - TEXT BASELINE MODEL")
print("--------------------------------")
print("Participants:", len(participants))
print("Evaluation: Leave-One-Out Cross Validation")

print("\nConfusion Matrix:")
print(confusion_matrix(labels, predictions))

print("\nClassification Report:")
print(classification_report(
    labels,
    predictions,
    zero_division=0
))

print("Accuracy:", accuracy_score(labels, predictions))

# 5. Train final prototype model on all 12 participants
model.fit(texts, labels)

Path("models/text").mkdir(parents=True, exist_ok=True)

import joblib

joblib.dump(
    model,
    "models/text/text_baseline_model.joblib"
)

print("\nFinal prototype model saved successfully!")
