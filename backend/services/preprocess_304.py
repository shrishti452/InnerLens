
import pandas as pd
import re
from pathlib import Path

input_file = Path(
    "datasets/raw/DAIC-WOZ/participants/304_P/304_TRANSCRIPT.csv"
)

output_file = Path(
    "datasets/processed/daic_304_cleaned_transcript.csv"
)

def clean_text(text):
    if pd.isna(text):
        return ""

    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

df = pd.read_csv(input_file, sep="\t")

participant = df[df["speaker"] == "Participant"].copy()

participant["cleaned_text"] = participant["value"].apply(clean_text)

participant = participant[participant["cleaned_text"] != ""]

output_file.parent.mkdir(parents=True, exist_ok=True)
participant.to_csv(output_file, index=False)

print("Preprocessing completed!")
print("Participant responses:", len(participant))
print("Output:", output_file)
