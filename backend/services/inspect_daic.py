
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = ROOT / "datasets" / "raw" / "DAIC-WOZ"

files = [
    "train_split_Depression_AVEC2017.csv",
    "dev_split_Depression_AVEC2017.csv",
    "test_split_Depression_AVEC2017.csv"
]

for filename in files:
    file_path = DATASET_PATH / filename

    print("\n" + "=" * 60)
    print("FILE:", filename)

    if not file_path.exists():
        print("File not found:", file_path)
        continue

    df = pd.read_csv(file_path)

    print("Number of rows:", len(df))
    print("Number of columns:", len(df.columns))

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nFirst 5 rows:")
    print(df.head().to_string(index=False))

print("\nDAIC-WOZ inspection completed!")
