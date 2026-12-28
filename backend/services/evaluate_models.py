import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix
)

PARTICIPANTS = [
    303, 304, 305, 310, 312, 313,
    319, 320, 321, 325, 330, 338
]

# Load labels
text_df = pd.read_csv(
    "datasets/processed/daic_text_participant_dataset_v2.csv"
).set_index("Participant_ID").loc[PARTICIPANTS]

y = text_df["PHQ8_Binary"].to_numpy()

# Load participant transcripts
texts = []

for pid in PARTICIPANTS:
    path = Path(
        f"datasets/processed/daic_{pid}_cleaned_transcript.csv"
    )
    df = pd.read_csv(path)
    texts.append(
        " ".join(df["cleaned_text"].fillna("").astype(str))
    )

# Load numerical modalities
audio_df = pd.read_csv(
    "datasets/processed/daic_audio_participant_dataset.csv"
).set_index("Participant_ID").loc[PARTICIPANTS]

facial_df = pd.read_csv(
    "datasets/processed/daic_facial_participant_dataset.csv"
).set_index("Participant_ID").loc[PARTICIPANTS]

audio_X = audio_df.drop(
    columns=["PHQ8_Binary", "PHQ8_Score"]
)

facial_X = facial_df.drop(
    columns=["PHQ8_Binary", "PHQ8_Score"]
)

# Verify labels
assert np.array_equal(
    y, audio_df["PHQ8_Binary"].to_numpy()
)
assert np.array_equal(
    y, facial_df["PHQ8_Binary"].to_numpy()
)

# Define models
text_model = Pipeline([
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

def numeric_model():
    return Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            class_weight="balanced",
            max_iter=1000,
            random_state=42
        ))
    ])

cv = LeaveOneOut()

# Generate out-of-fold probabilities
text_prob = cross_val_predict(
    text_model, texts, y,
    cv=cv, method="predict_proba"
)[:, 1]

audio_prob = cross_val_predict(
    numeric_model(), audio_X, y,
    cv=cv, method="predict_proba"
)[:, 1]

facial_prob = cross_val_predict(
    numeric_model(), facial_X, y,
    cv=cv, method="predict_proba"
)[:, 1]

fusion_prob = (
    text_prob + audio_prob + facial_prob
) / 3

results = {
    "Text": text_prob,
    "Audio": audio_prob,
    "Facial": facial_prob,
    "Fusion": fusion_prob
}

# Evaluation report
print("\nINNERLENS - MODEL COMPARISON")
print("=" * 60)

for name, probabilities in results.items():

    predictions = (probabilities >= 0.5).astype(int)

    print(f"\n{name.upper()} MODEL")
    print("-" * 35)

    print("Accuracy:",
          round(accuracy_score(y, predictions), 4))

    print("Balanced Accuracy:",
          round(balanced_accuracy_score(y, predictions), 4))

    print("Precision:",
          round(precision_score(y, predictions, zero_division=0), 4))

    print("Recall:",
          round(recall_score(y, predictions, zero_division=0), 4))

    print("F1 Score:",
          round(f1_score(y, predictions, zero_division=0), 4))

    print("ROC-AUC:",
          round(roc_auc_score(y, probabilities), 4))

    print("Confusion Matrix:")
    print(confusion_matrix(y, predictions))

print("\nNOTE: Results are exploratory, based on only 12 participants.")
print("\nPARTICIPANT-WISE MODEL PREDICTIONS")
print("=" * 75)

diagnostic = pd.DataFrame({
    "Participant_ID": PARTICIPANTS,
    "Actual_Label": y
})

for name, probabilities in results.items():
    diagnostic[f"{name}_Probability"] = np.round(probabilities, 3)
    diagnostic[f"{name}_Prediction"] = (
        probabilities >= 0.5
    ).astype(int)

print(diagnostic.to_string(index=False))