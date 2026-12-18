
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from pathlib import Path

input_file = "datasets/processed/daic_304_cleaned_transcript.csv"
output_file = "datasets/processed/daic_304_tfidf_features.csv"

df = pd.read_csv(input_file)

texts = df["cleaned_text"].fillna("").astype(str)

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

Path(output_file).parent.mkdir(parents=True, exist_ok=True)
features_df.to_csv(output_file, index=False)

print("TF-IDF extraction completed!")
print("Responses:", len(features_df))
print("Features:", len(features_df.columns))
print("Saved:", output_file)
