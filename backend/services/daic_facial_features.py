import pandas as pd
import numpy as np
from pathlib import Path

PARTICIPANTS = [
    303, 304, 305, 310, 312, 313,
    319, 320, 321, 325, 330, 338
]

results = []

for pid in PARTICIPANTS:

    file_path = Path(
        f"datasets/raw/DAIC-WOZ/participants/"
        f"{pid}_P/{pid}_CLNF_features.txt"
    )

    if not file_path.exists():
        print(f"Facial file missing: {pid}")
        continue

    df = pd.read_csv(file_path, sep=",")
    df.columns = df.columns.str.strip()

    # Keep only successful facial detections
    df = df[df["success"] == 1]

    if df.empty:
        print(f"No valid facial frames: {pid}")
        continue

    x_cols = [c for c in df.columns if c.startswith("x")]
    y_cols = [c for c in df.columns if c.startswith("y")]

    features = {
        "Participant_ID": pid,
        "Valid_Frames": len(df),
        "Detection_Rate": len(df) / len(pd.read_csv(file_path, sep=r"\s+")),
        "Mean_Face_X": df[x_cols].mean().mean(),
        "Mean_Face_Y": df[y_cols].mean().mean(),
        "Face_X_Std": df[x_cols].std().mean(),
        "Face_Y_Std": df[y_cols].std().mean()
    }

    results.append(features)
    print(f"Processed participant {pid}")

output = Path("datasets/processed")
output.mkdir(parents=True, exist_ok=True)

result_df = pd.DataFrame(results)
result_df.to_csv(
    output / "daic_facial_participant_features.csv",
    index=False
)

print("\nFacial feature extraction completed!")
print("Shape:", result_df.shape)
print(result_df.head())