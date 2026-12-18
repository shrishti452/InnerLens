
import pandas as pd
from pathlib import Path

participants = [303, 304, 305, 319]

all_features = []

for participant_id in participants:

    file_path = Path(
        f"datasets/processed/daic_{participant_id}_tfidf_features.csv"
    )

    if not file_path.exists():
        print(f"Features missing for {participant_id}")
        continue

    df = pd.read_csv(file_path)

    # Aggregate all responses into one participant-level row
    participant_features = df.mean().to_frame().T

    participant_features["Participant_ID"] = participant_id

    all_features.append(participant_features)

# Combine participant features
dataset = pd.concat(all_features, ignore_index=True)

# Load official PHQ-8 training labels
labels = pd.read_csv(
    "datasets/raw/DAIC-WOZ/train_split_Depression_AVEC2017.csv"
)

labels = labels[
    ["Participant_ID", "PHQ8_Binary", "PHQ8_Score"]
]

# Attach labels using participant ID
dataset = dataset.merge(
    labels,
    on="Participant_ID",
    how="inner"
)

# Save final participant-level text dataset
output_file = Path(
    "datasets/processed/daic_text_participant_dataset.csv"
)

dataset.to_csv(output_file, index=False)

print("Participant-level text dataset created!")
print("Shape:", dataset.shape)
print("\nDataset:")
print(dataset[["Participant_ID", "PHQ8_Binary", "PHQ8_Score"]])
print("\nSaved:", output_file)
