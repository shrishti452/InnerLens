
import pandas as pd

facial = pd.read_csv(
    "datasets/processed/daic_facial_participant_features_v2.csv"
)

labels = pd.read_csv(
    "datasets/raw/DAIC-WOZ/train_split_Depression_AVEC2017.csv"
)

labels = labels[
    ["Participant_ID", "PHQ8_Binary", "PHQ8_Score"]
]

dataset = facial.merge(
    labels,
    on="Participant_ID",
    how="inner",
    validate="one_to_one"
)

dataset.to_csv(
    "datasets/processed/daic_facial_participant_dataset_v2.csv",
    index=False
)

print("Facial V2 dataset created!")
print("Shape:", dataset.shape)
print(dataset[["Participant_ID", "PHQ8_Binary", "PHQ8_Score"]])
print("Missing values:", dataset.isnull().sum().sum())
