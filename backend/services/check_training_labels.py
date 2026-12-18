
import pandas as pd

file_path = "datasets/raw/DAIC-WOZ/train_split_Depression_AVEC2017.csv"

df = pd.read_csv(file_path)

print("PHQ-8 label distribution:")
print(df["PHQ8_Binary"].value_counts().sort_index())

print("\nParticipants with label 0:")
print(df[df["PHQ8_Binary"] == 0]["Participant_ID"].tolist())

print("\nParticipants with label 1:")
print(df[df["PHQ8_Binary"] == 1]["Participant_ID"].tolist())
