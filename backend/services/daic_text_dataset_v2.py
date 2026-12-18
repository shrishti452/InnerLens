
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer

PARTICIPANTS = [
    303, 304, 305, 310, 312, 313,
    319, 320, 321, 325, 330, 338
]

all_texts = []
participant_ids = []

# Collect cleaned responses from all participants
for participant_id in PARTICIPANTS:
    file_path = Path(
        f"datasets/processed/daic_{participant_id}_cleaned_transcript.csv"
    )

    if not file_path.exists():
        raise FileNotFoundError(f"Missing file: {file_path}")

    df = pd.read_csv(file_path)

    texts = df["cleaned_text"].fillna("").astype(str).tolist()

    if not texts:
        raise ValueError(f"No text responses for {participant_id}")

    # Combine all responses into one participant-level document
    combined_text = " ".join(texts)

    all_texts.append(combined_text)
    participant_ids.append(participant_id)

# One shared vocabulary for all participants
vectorizer = TfidfVectorizer(
    max_features=100,
    ngram_range=(1, 2),
    stop_words="english"
)

tfidf_matrix = vectorizer.fit_transform(all_texts)

features_df = pd.DataFrame(
    tfidf_matrix.toarray(),
    columns=vectorizer.get_feature_names_out()
)

features_df.insert(0, "Participant_ID", participant_ids)

# Attach official PHQ-8 labels
labels = pd.read_csv(
    "datasets/raw/DAIC-WOZ/train_split_Depression_AVEC2017.csv"
)

labels = labels[
    ["Participant_ID", "PHQ8_Binary", "PHQ8_Score"]
]

dataset = features_df.merge(
    labels,
    on="Participant_ID",
    how="inner",
    validate="one_to_one"
)

output_file = Path(
    "datasets/processed/daic_text_participant_dataset_v2.csv"
)

dataset.to_csv(output_file, index=False)

print("Shared TF-IDF dataset created!")
print("Shape:", dataset.shape)
print("\nParticipant labels:")
print(dataset[["Participant_ID", "PHQ8_Binary", "PHQ8_Score"]])
print("\nUnique feature columns:", len(vectorizer.get_feature_names_out()))
print("Missing values:", dataset.isnull().sum().sum())
print("Saved:", output_file)
