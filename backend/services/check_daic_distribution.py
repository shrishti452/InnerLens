
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = ROOT / "datasets" / "raw" / "DAIC-WOZ"

files = [
    "train_split_Depression_AVEC2017.csv",
    "dev_split_Depression_AVEC2017.csv"
]

for filename in files:
    file_path = DATASET_PATH / filename

    df = pd.read_csv(file_path)

    print("\n" + "=" * 50)
    print("DATASET:", filename)

    print("\nPHQ8 Binary Distribution:")
    print(df["PHQ8_Binary"].value_counts().sort_index())

    print("\nPercentage Distribution:")
    print(
        df["PHQ8_Binary"]
        .value_counts(normalize=True)
        .sort_index()
        .mul(100)
        .round(2)
    )

    print("\nPHQ8 Score Statistics:")
    print(df["PHQ8_Score"].describe())

    print("\nMissing Values:")
    print(df.isnull().sum())

print("\nDistribution analysis completed!")
