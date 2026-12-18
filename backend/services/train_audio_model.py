
import pandas as pd
import joblib

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report
)

# 1. Load audio participant dataset
df = pd.read_csv(
    "datasets/processed/daic_audio_participant_dataset.csv"
)

# 2. Separate features and labels
X = df.drop(
    columns=["Participant_ID", "PHQ8_Binary", "PHQ8_Score"]
)

y = df["PHQ8_Binary"]

# 3. Create ML pipeline
model = Pipeline([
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

# 4. Leave-One-Out Cross Validation
cv = LeaveOneOut()

predictions = cross_val_predict(
    model,
    X,
    y,
    cv=cv
)

# 5. Evaluation
print("INNERLENS - AUDIO BASELINE MODEL")
print("--------------------------------")
print("Participants:", len(df))
print("Audio Features:", X.shape[1])
print("Evaluation: Leave-One-Out Cross Validation")

print("\nConfusion Matrix:")
print(confusion_matrix(y, predictions))

print("\nClassification Report:")
print(classification_report(
    y,
    predictions,
    zero_division=0
))

print("Accuracy:", accuracy_score(y, predictions))

# 6. Train final prototype model
model.fit(X, y)

Path("models/voice").mkdir(parents=True, exist_ok=True)

joblib.dump(
    model,
    "models/voice/audio_baseline_model.joblib"
)

print("\nAudio prototype model saved successfully!")
