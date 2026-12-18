
import pandas as pd
import re
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer


def clean_text(text):
    if pd.isna(text):
        return ""

    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s']", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def process_participant(participant_id):
    participant_id = str(participant_id)

    input_file = Path(
        f"datasets/raw/DAIC-WOZ/participants/"
        f"{participant_id}_P/{participant_id}_TRANSCRIPT.csv"
    )

    output_dir = Path("datasets/processed")
    output_dir.mkdir(parents=True, exist_ok=True)

    if not input_file.exists():
        print(f"Transcript not found for participant {participant_id}")
        return

    df = pd.read_csv(input_file, sep="\t")

    participant = df[df["speaker"] == "Participant"].copy()

    participant["cleaned_text"] = participant["value"].apply(clean_text)

    participant = participant[
        participant["cleaned_text"] != ""
    ]

    cleaned_file = output_dir / f"daic_{participant_id}_cleaned_transcript.csv"
    participant.to_csv(cleaned_file, index=False)

    texts = participant["cleaned_text"].fillna("").astype(str)

    vectorizer = TfidfVectorizer(
        max_features=100,
        ngram_range=(1, 2),
        stop_words="english"
    )

    tfidf_matrix = vectorizer.fit_transform(texts)

    features_df = pd.DataFrame(
        tfidf_matrix.toarray(),
        columns=vectorizer.get_feature_names_out()
    )

    features_file = output_dir / f"daic_{participant_id}_tfidf_features.csv"
    features_df.to_csv(features_file, index=False)

    print(f"\nParticipant {participant_id} processed!")
    print("Responses:", len(participant))
    print("TF-IDF features:", len(features_df.columns))
    print("Cleaned transcript:", cleaned_file)
    print("TF-IDF output:", features_file)


if __name__ == "__main__":
    participants = [
        303, 304, 305, 310, 312, 313,
        319, 320, 321, 325, 330, 338
    ]

    for participant_id in participants:
        process_participant(participant_id)
