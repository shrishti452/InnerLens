
import re
import pandas as pd
from pathlib import Path


def clean_text(text):
    """Clean a single text response."""

    if pd.isna(text):
        return ""

    text = str(text)

    # Convert text to lowercase
    text = text.lower()

    # Remove punctuation and special characters
    text = re.sub(r"[^a-z0-9\s']", " ", text)

    # Remove extra spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


def preprocess_transcript(input_path, output_path):

    # Read tab-separated transcript
    df = pd.read_csv(input_path, sep="\t")

    # Keep only participant responses
    participant = df[df["speaker"] == "Participant"].copy()

    # Clean participant text
    participant["cleaned_text"] = participant["value"].apply(clean_text)

    # Remove empty responses
    participant = participant[participant["cleaned_text"] != ""]

    # Save processed data
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    participant.to_csv(output_path, index=False)

    print("Text preprocessing completed!")
    print("Total responses:", len(participant))
    print("Output saved to:", output_path)


if __name__ == "__main__":

    input_file = (
    "datasets/raw/DAIC-WOZ/participants/303_P/303_TRANSCRIPT.csv"
)

    output_file = (
        "datasets/processed/daic_303_cleaned_transcript.csv"
    )

    preprocess_transcript(input_file, output_file)
