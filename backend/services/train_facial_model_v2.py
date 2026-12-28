
import pandas as pd
import joblib

from pathlib import Path
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    accuracy_score
)

# Load V2 facial dataset
df = pd.read_csv(
    "datasets/processed/daic_facial_participant_dataset_v2.csv"
)

X = df.drop(
    columns=["Participant_ID", "PHQ8_Binary", "PHQ8_Score"]
)

y = df["PHQ8_Binary"]

# Model pipeline
model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=2000,
        C=0.1,
        random_state=42
    ))
])

# Leave-One-Out Cross Validation
loo = LeaveOneOut()

predictions = cross_val_predict(
    model,
    X,
    y,
    cv=loo
)

print("\nINNERLENS - FACIAL GEOMETRY V2")
print("--------------------------------")
print("Participants:", len(df))
print("Facial Features:", X.shape[1])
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

# Train final model on all available participants
model.fit(X, y)

output = Path("models/facial")
output.mkdir(parents=True, exist_ok=True)

joblib.dump(
    {
        "model": model,
        "feature_columns": X.columns.tolist(),
        "threshold": 0.5
    },
    output / "facial_geometry_v2_model.joblib"
)

print("\nFacial Geometry V2 model saved successfully!")
