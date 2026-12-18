
import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneOut
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report
)

# ------------------------------------------------
# 1. Load all three modalities
# ------------------------------------------------

text_participants = [
    303, 304, 305, 310, 312, 313,
    319, 320, 321, 325, 330, 338
]

texts = []

for pid in text_participants:
    path = Path(
        f"datasets/processed/daic_{pid}_cleaned_transcript.csv"
    )

    df = pd.read_csv(path)

    combined_text = " ".join(
        df["cleaned_text"].fillna("").astype(str)
    )

    texts.append(combined_text)

audio_df = pd.read_csv(
    "datasets/processed/daic_audio_participant_dataset.csv"
)

facial_df = pd.read_csv(
    "datasets/processed/daic_facial_participant_dataset.csv"
)

# ------------------------------------------------
# 2. Align participants across modalities
# ------------------------------------------------

audio_df = audio_df.set_index("Participant_ID").loc[text_participants]
facial_df = facial_df.set_index("Participant_ID").loc[text_participants]

y = audio_df["PHQ8_Binary"].to_numpy()

if not np.array_equal(
    y,
    facial_df["PHQ8_Binary"].to_numpy()
):
    raise ValueError("PHQ-8 labels do not match!")

audio_X = audio_df.drop(
    columns=["PHQ8_Binary", "PHQ8_Score"]
)

facial_X = facial_df.drop(
    columns=["PHQ8_Binary", "PHQ8_Score"]
)

# Remove participant IDs if present
audio_X = audio_X.drop(columns=["Participant_ID"], errors="ignore")
facial_X = facial_X.drop(columns=["Participant_ID"], errors="ignore")

# ------------------------------------------------
# 3. Define individual modality pipelines
# ------------------------------------------------

def create_text_model():
    return Pipeline([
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


def create_numeric_model():
    return Pipeline([
        ("scaler", StandardScaler()),
        (
            "classifier",
            LogisticRegression(
                class_weight="balanced",
                max_iter=1000,
                random_state=42
            )
        )
    ])


# ------------------------------------------------
# 4. Out-of-fold probability fusion
# ------------------------------------------------

cv = LeaveOneOut()

text_probabilities = np.zeros(len(y))
audio_probabilities = np.zeros(len(y))
facial_probabilities = np.zeros(len(y))

for train_idx, test_idx in cv.split(audio_X):

    # Text model
    text_model = create_text_model()

    text_model.fit(
        [texts[i] for i in train_idx],
        y[train_idx]
    )

    text_probabilities[test_idx] = (
        text_model.predict_proba(
            [texts[i] for i in test_idx]
        )[:, list(text_model.classes_).index(1)]
    )

    # Audio model
    audio_model = create_numeric_model()

    audio_model.fit(
        audio_X.iloc[train_idx],
        y[train_idx]
    )

    audio_probabilities[test_idx] = (
        audio_model.predict_proba(
            audio_X.iloc[test_idx]
        )[:, list(audio_model.classes_).index(1)]
    )

    # Facial model
    facial_model = create_numeric_model()

    facial_model.fit(
        facial_X.iloc[train_idx],
        y[train_idx]
    )

    facial_probabilities[test_idx] = (
        facial_model.predict_proba(
            facial_X.iloc[test_idx]
        )[:, list(facial_model.classes_).index(1)]
    )

# ------------------------------------------------
# 5. Combine probabilities
# ------------------------------------------------

fusion_probabilities = (
    text_probabilities
    + audio_probabilities
    + facial_probabilities
) / 3

fusion_predictions = (
    fusion_probabilities >= 0.5
).astype(int)

# ------------------------------------------------
# 6. Evaluate fusion model
# ------------------------------------------------

print("\nINNERLENS - MULTIMODAL FUSION MODEL")
print("-----------------------------------")

print("Participants:", len(y))
print("Modalities: Text + Audio + Facial")
print("Evaluation: Leave-One-Out Cross Validation")

print("\nConfusion Matrix:")
print(confusion_matrix(y, fusion_predictions))

print("\nClassification Report:")
print(classification_report(
    y,
    fusion_predictions,
    zero_division=0
))

print(
    "Fusion Accuracy:",
    accuracy_score(y, fusion_predictions)
)

# ------------------------------------------------
# 7. Train final models on all participants
# ------------------------------------------------

final_text_model = create_text_model()
final_audio_model = create_numeric_model()
final_facial_model = create_numeric_model()

final_text_model.fit(texts, y)
final_audio_model.fit(audio_X, y)
final_facial_model.fit(facial_X, y)

# ------------------------------------------------
# 8. Save complete fusion system
# ------------------------------------------------

Path("models/fusion").mkdir(
    parents=True,
    exist_ok=True
)

fusion_system = {
    "text_model": final_text_model,
    "audio_model": final_audio_model,
    "facial_model": final_facial_model,
    "fusion_weights": {
        "text": 1 / 3,
        "audio": 1 / 3,
        "facial": 1 / 3
    },
    "threshold": 0.5,
    "text_participant_ids": text_participants,
    "feature_columns": {
        "audio": list(audio_X.columns),
        "facial": list(facial_X.columns)
    }
}

joblib.dump(
    fusion_system,
    "models/fusion/multimodal_fusion_model.joblib"
)

print("\nMultimodal fusion model saved successfully!")
