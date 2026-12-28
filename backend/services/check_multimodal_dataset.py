
import pandas as pd
from pathlib import Path

BASE = Path("datasets/processed")

files = {
    "Text": BASE / "daic_text_participant_dataset_v2.csv",
    "Audio": BASE / "daic_audio_participant_dataset.csv",
    "Facial": BASE / "daic_facial_participant_dataset.csv",
}

datasets = {}

print("\nINNERLENS - MULTIMODAL DATA QUALITY AUDIT")
print("=" * 48)

for name, path in files.items():
    if not path.exists():
        raise FileNotFoundError(f"{name} dataset not found: {path}")

    df = pd.read_csv(path)
    datasets[name] = df

    print(f"\n{name.upper()} DATASET")
    print("-" * 30)
    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Unique participants:", df["Participant_ID"].nunique())
    print("Duplicate participant IDs:", df["Participant_ID"].duplicated().sum())
    print("Missing values:", df.isnull().sum().sum())

    if "PHQ8_Binary" in df.columns:
        print("Label distribution:",
              df["PHQ8_Binary"].value_counts().to_dict())

    if "PHQ8_Score" in df.columns:
        print("PHQ-8 score range:",
              df["PHQ8_Score"].min(),
              "to",
              df["PHQ8_Score"].max())

# Compare participant IDs
id_sets = {
    name: set(df["Participant_ID"].astype(int))
    for name, df in datasets.items()
}

print("\nPARTICIPANT ALIGNMENT")
print("-" * 30)

for name, ids in id_sets.items():
    print(name, "participants:", sorted(ids))

same_ids = (
    id_sets["Text"] == id_sets["Audio"] == id_sets["Facial"]
)

print("Same participants in all modalities:", same_ids)

# Compare labels
label_sets = {}

for name, df in datasets.items():
    label_sets[name] = (
        df.set_index("Participant_ID")["PHQ8_Binary"].sort_index()
    )

labels_match = (
    label_sets["Text"].equals(label_sets["Audio"])
    and label_sets["Audio"].equals(label_sets["Facial"])
)

print("Labels match across modalities:", labels_match)

# Check numerical feature quality
for name, df in datasets.items():
    features = df.drop(
        columns=["Participant_ID", "PHQ8_Binary", "PHQ8_Score"],
        errors="ignore"
    )

    numeric = features.select_dtypes(include="number")

    print(f"\n{name.upper()} FEATURE CHECK")
    print("Numerical features:", numeric.shape[1])
    print("Infinite values:", int(numeric.isin([float("inf"), float("-inf")]).sum().sum()))
    print("Constant features:", numeric.columns[numeric.nunique() <= 1].tolist())

print("\nFINAL CHECK")
print("All participant IDs aligned:", same_ids)
print("All labels aligned:", labels_match)

if same_ids and labels_match:
    print("Result: Dataset alignment passed.")
else:
    print("Result: Dataset alignment needs correction.")
