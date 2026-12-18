
import pandas as pd
from pathlib import Path

base = Path("datasets/raw/DAIC-WOZ")

files = [
    "train_split_Depression_AVEC2017.csv",
    "dev_split_Depression_AVEC2017.csv",
    "test_split_Depression_AVEC2017.csv"
]

for file in files:
    df = pd.read_csv(base / file)

    id_col = next(
        (col for col in df.columns if col.lower() == "participant_id"),
        None
    )

    if id_col is None:
        print(file, "-> Participant ID column not found")
        continue

    result = df[df[id_col].astype(str) == "301"]

    print("\n", file)
    if result.empty:
        print("Participant 300 not found")
    else:
        print(result.to_string(index=False))
