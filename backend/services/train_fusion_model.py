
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

# 1. Participant IDs
PARTICIPANTS = [
    303, 304, 305, 310, 312, 313,
    319, 320, 321, 325, 330, 338
]

# 2. Load participant transcripts
texts = []

for pid in PARTICIPANTS:
    path = Path(
        f"datasets/processed/daic_{pid}_cleaned_transcript.csv"
    )

    if not path.exists():
        raise FileNotFoundError(f"Transcript missing: {pid}")

    df = pd.read_csv(path)

    combined_text = " ".join(
        df["cleaned_text"].fillna("").astype(str)
    )

    texts.append(combined_text)

# 3. Load updated audio and facial V2 datasets
audio_df = pd.read_csv(
    "datasets/processed/daic_audio_participant_dataset.csv"
)

facial_df = pd.read_csv(
    "datasets/processed/daic_facial_participant_dataset_v2.csv"
)

# 4. Align participant IDs
audio_df = audio_df.set_index("Participant_ID")

facial_df = facial_df.set_index("Participant_ID")

audio_df = audio_df.loc[PARTICIPANTS]
facial_df = facial_df.loc[PARTICIPANTS]

y = audio_df["PHQ8_Binary"].to_numpy()

if not np.array_equal(
    y, facial_df["PHQ8_Binary"].to_numpy()
):
    raise ValueError("Audio and facial labels do not match!")

if not np.array_equal(
    audio_df["PHQ8_Score"].to_numpy(),
    facial_df["PHQ8_Score"].to_numpy()
):
    raise ValueError("PHQ-8 scores do not match!")

# 5. Prepare numerical features
audio_X = audio_df.drop(
    columns=["PHQ8_Binary", "PHQ8_Score"]
)

facial_X = facial_df.drop(
    columns=["PHQ8_Binary", "PHQ8_Score"]
)

print("Participants:", len(y))
print("Text samples:", len(texts))
print("Audio features:", audio_X.shape[1])
print("Facial V2 features:", facial_X.shape[1])


# 6. Define model pipelines
def create_text_model():
    return Pipeline([
        ("tfidf", TfidfVectorizer(
            max_features=100,
            ngram_range=(1, 2),
            stop_words="english"
        )),
        ("classifier", LogisticRegression(
            class_weight="balanced",
            max_iter=1000,
            random_state=42
        ))
    ])


def create_numeric_model():
    return Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            class_weight="balanced",
            max_iter=2000,
            C=0.1,
            random_state=42
        ))
    ])


# 7. Out-of-fold probability predictions
cv = LeaveOneOut()

text_probabilities = np.zeros(len(y))
audio_probabilities = np.zeros(len(y))
facial_probabilities = np.zeros(len(y))


def positive_probability(model, X):
    class_index = list(model.classes_).index(1)
    return model.predict_proba(X)[:, class_index]


for train_idx, test_idx in cv.split(audio_X):

    # Text
    text_model = create_text_model()

    text_model.fit(
        [texts[i] for i in train_idx],
        y[train_idx]
    )

    text_probabilities[test_idx] = positive_probability(
        text_model,
        [texts[i] for i in test_idx]
    )

    # Audio
    audio_model = create_numeric_model()

    audio_model.fit(
        audio_X.iloc[train_idx],
        y[train_idx]
    )

    audio_probabilities[test_idx] = positive_probability(
        audio_model,
        audio_X.iloc[test_idx]
    )

    # Facial V2
    facial_model = create_numeric_model()

    facial_model.fit(
        facial_X.iloc[train_idx],
        y[train_idx]
    )

    facial_probabilities[test_idx] = positive_probability(
        facial_model,
        facial_X.iloc[test_idx]
    )


# 8. Equal-weight probability fusion
fusion_probabilities = (
    text_probabilities
    + audio_probabilities
    + facial_probabilities
) / 3

fusion_predictions = (
    fusion_probabilities >= 0.5
).astype(int)


# 9. Evaluation
def evaluate_model(name, predictions):
    print(f"\n{name}")
    print("-" * 35)

    print("Confusion Matrix:")
    print(confusion_matrix(y, predictions))

    print("\nClassification Report:")
    print(classification_report(
        y, predictions, zero_division=0
    ))

    print("Accuracy:", accuracy_score(y, predictions))


print("\nINNERLENS - UPDATED MULTIMODAL EVALUATION")
print("------------------------------------------")
print("Evaluation: Leave-One-Out Cross Validation")

evaluate_model(
    "TEXT MODEL",
    (text_probabilities >= 0.5).astype(int)
)

evaluate_model(
    "AUDIO MODEL",
    (audio_probabilities >= 0.5).astype(int)
)

evaluate_model(
    "FACIAL GEOMETRY V2 MODEL",
    (facial_probabilities >= 0.5).astype(int)
)

evaluate_model(
    "MULTIMODAL FUSION MODEL",
    fusion_predictions
)


# 10. Train final models on all participants
final_text_model = create_text_model()
final_audio_model = create_numeric_model()
final_facial_model = create_numeric_model()

final_text_model.fit(texts, y)
final_audio_model.fit(audio_X, y)
final_facial_model.fit(facial_X, y)


# 11. Save updated fusion system separately
output = Path("models/fusion")
output.mkdir(parents=True, exist_ok=True)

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
    "fusion_method": "equal_weight_probability_average",

    "participant_ids": PARTICIPANTS,

    "feature_columns": {
        "audio": list(audio_X.columns),
        "facial": list(facial_X.columns)
    }
}

joblib.dump(
    fusion_system,
    output / "multimodal_fusion_v2_model.joblib"
)

print("\nUpdated multimodal fusion V2 saved successfully!")
