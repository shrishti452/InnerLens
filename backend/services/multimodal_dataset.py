import pandas as pd

text = pd.read_csv(
    "datasets/processed/daic_text_participant_dataset_v2.csv"
)

audio = pd.read_csv(
    "datasets/processed/daic_audio_participant_dataset.csv"
)

facial = pd.read_csv(
    "datasets/processed/daic_facial_participant_dataset.csv"
)

# Remove duplicate labels before merging
audio = audio.drop(columns=["PHQ8_Binary", "PHQ8_Score"])
facial = facial.drop(columns=["PHQ8_Binary", "PHQ8_Score"])

# Merge all three modalities
dataset = text.merge(audio, on="Participant_ID")
dataset = dataset.merge(facial, on="Participant_ID")

dataset.to_csv(
    "datasets/processed/multimodal_participant_dataset.csv",
    index=False
)

print("Multimodal dataset created!")
print("Shape:", dataset.shape)
print("Participants:", dataset["Participant_ID"].nunique())
print("Missing values:", dataset.isnull().sum().sum())
print(dataset[["Participant_ID", "PHQ8_Binary", "PHQ8_Score"]])