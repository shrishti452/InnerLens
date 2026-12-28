
import pandas as pd
import numpy as np

df = pd.read_csv(
    "datasets/processed/daic_audio_participant_dataset.csv"
)

feature_cols = [
    col for col in df.columns
    if col not in [
        "Participant_ID",
        "PHQ8_Binary",
        "PHQ8_Score"
    ]
]

print("INNERLENS - AUDIO FEATURE ANALYSIS")
print("----------------------------------")

print("Dataset shape:", df.shape)
print("Total features:", len(feature_cols))

print("\nFeature statistics:")
print(df[feature_cols].describe().round(3).to_string())

print("\nFeature correlation with PHQ8_Binary:")
correlation = (
    df[feature_cols + ["PHQ8_Binary"]]
    .corr(numeric_only=True)["PHQ8_Binary"]
    .drop("PHQ8_Binary")
    .sort_values(key=abs, ascending=False)
)

print(correlation.round(3).to_string())

print("\nHighly correlated feature pairs:")
corr_matrix = df[feature_cols].corr().abs()

for i in range(len(feature_cols)):
    for j in range(i + 1, len(feature_cols)):
        if corr_matrix.iloc[i, j] > 0.90:
            print(
                feature_cols[i],
                "<->",
                feature_cols[j],
                ":",
                round(corr_matrix.iloc[i, j], 3)
            )
