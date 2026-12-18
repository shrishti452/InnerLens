
import pandas as pd
from pathlib import Path

folder = Path("datasets/raw/DAIC-WOZ/participants/304_P")

transcript = list(folder.glob("*TRANSCRIPT*"))

if not transcript:
    print("Transcript file not found!")
else:
    df = pd.read_csv(transcript[0], sep="\t")

    print("File:", transcript[0].name)
    print("Shape:", df.shape)
    print("Columns:", df.columns.tolist())
    print("\nSpeakers:")
    print(df["speaker"].value_counts())
    print("\nParticipant responses:",
    (df["speaker"] == "Participant").sum())
