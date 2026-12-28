
import pandas as pd
import numpy as np
from pathlib import Path

PARTICIPANTS = [
    303, 304, 305, 310, 312, 313,
    319, 320, 321, 325, 330, 338
]


def distance(a, b):
    return np.linalg.norm(a - b, axis=1)


def extract_geometry(df):

    # Extract 68 facial landmark coordinates
    x = df[[f"x{i}" for i in range(68)]].to_numpy(dtype=float)
    y = df[[f"y{i}" for i in range(68)]].to_numpy(dtype=float)

    points = np.stack([x, y], axis=2)

    # Inter-eye distance for scale normalization
    inter_eye = distance(points[:, 36], points[:, 45])
    inter_eye = np.maximum(inter_eye, 1e-6)

    # Eye Aspect Ratio (EAR)
    left_ear = (
        distance(points[:, 37], points[:, 41]) +
        distance(points[:, 38], points[:, 40])
    ) / (2 * np.maximum(distance(points[:, 36], points[:, 39]), 1e-6))

    right_ear = (
        distance(points[:, 43], points[:, 47]) +
        distance(points[:, 44], points[:, 46])
    ) / (2 * np.maximum(distance(points[:, 42], points[:, 45]), 1e-6))

    average_ear = (left_ear + right_ear) / 2

    # Mouth Aspect Ratio (MAR)
    mar = (
        distance(points[:, 61], points[:, 67]) +
        distance(points[:, 62], points[:, 66]) +
        distance(points[:, 63], points[:, 65])
    ) / (
        3 * np.maximum(distance(points[:, 60], points[:, 64]), 1e-6)
    )

    # Normalized mouth width
    mouth_width = distance(points[:, 48], points[:, 54]) / inter_eye

    # Normalized eyebrow-to-eye distance
    left_brow_eye = (
        distance(points[:, 19:22].mean(axis=1),
                 points[:, 37:40].mean(axis=1))
        / inter_eye
    )

    right_brow_eye = (
        distance(points[:, 24:27].mean(axis=1),
                 points[:, 43:46].mean(axis=1))
        / inter_eye
    )

    return {
        "Left_EAR": left_ear,
        "Right_EAR": right_ear,
        "Average_EAR": average_ear,
        "Mouth_Aspect_Ratio": mar,
        "Normalized_Mouth_Width": mouth_width,
        "Left_Brow_Eye_Distance": left_brow_eye,
        "Right_Brow_Eye_Distance": right_brow_eye
    }


results = []

for pid in PARTICIPANTS:

    file_path = Path(
        f"datasets/raw/DAIC-WOZ/participants/"
        f"{pid}_P/{pid}_CLNF_features.txt"
    )

    if not file_path.exists():
        print(f"Facial file missing: {pid}")
        continue

    try:
        df = pd.read_csv(file_path, sep=",")
        df.columns = df.columns.str.strip()

        total_frames = len(df)

        # Keep successfully detected frames
        df["success"] = pd.to_numeric(
            df["success"], errors="coerce"
        )

        df = df[df["success"] == 1].copy()

        coordinate_cols = (
            [f"x{i}" for i in range(68)] +
            [f"y{i}" for i in range(68)]
        )

        df[coordinate_cols] = df[coordinate_cols].apply(
            pd.to_numeric, errors="coerce"
        )

        df = df.dropna(subset=coordinate_cols)

        if len(df) < 2:
            print(f"Insufficient valid frames: {pid}")
            continue

        # Sort by timestamp if available
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_numeric(
                df["timestamp"], errors="coerce"
            )
            df = df.sort_values("timestamp")

        measurements = extract_geometry(df)

        features = {
            "Participant_ID": pid,
            "Valid_Frames": len(df),
            "Detection_Rate": len(df) / total_frames
        }

        # Statistical and temporal features
        for name, values in measurements.items():

            features[f"{name}_Mean"] = np.mean(values)
            features[f"{name}_Std"] = np.std(values)
            features[f"{name}_Q10"] = np.quantile(values, 0.10)
            features[f"{name}_Q90"] = np.quantile(values, 0.90)

            features[f"{name}_Movement"] = np.mean(
                np.abs(np.diff(values))
            )

        results.append(features)

        print(f"Processed participant {pid}")

    except Exception as e:
        print(f"Error processing {pid}: {e}")


# Save V2 separately to preserve old features
output = Path("datasets/processed")
output.mkdir(parents=True, exist_ok=True)

result_df = pd.DataFrame(results)

result_df.to_csv(
    output / "daic_facial_participant_features_v2.csv",
    index=False
)

print("\nFacial geometry V2 extraction completed!")
print("Shape:", result_df.shape)
print(result_df.head())
