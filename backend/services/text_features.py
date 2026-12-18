
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from pathlib import Path


def extract_tfidf_features(input_path, output_path):

    # Load cleaned transcript
    df = pd.read_csv(input_path)

    # Get cleaned text
    texts = df["cleaned_text"].fillna("").astype(str)

    # Initialize TF-IDF
    vectorizer = TfidfVectorizer(
        max_features=100,
        ngram_range=(1, 2),
        stop_words="english"
    )

    # Convert text into numerical features
    tfidf_matrix = vectorizer.fit_transform(texts)

    # Convert features into DataFrame
    feature_names = vectorizer.get_feature_names_out()

    features_df = pd.DataFrame(
        tfidf_matrix.toarray(),
        columns=feature_names
    )

    # Save features
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    features_df.to_csv(output_path, index=False)

    print("TF-IDF extraction completed!")
    print("Number of responses:", len(features_df))
    print("Number of features:", len(feature_names))
    print("Output saved to:", output_path)


if __name__ == "__main__":

    input_file = "datasets/processed/daic_303_cleaned_transcript.csv"

    output_file = "datasets/processed/daic_303_tfidf_features.csv"

    extract_tfidf_features(input_file, output_file)
