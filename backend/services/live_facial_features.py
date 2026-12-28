
import pandas as pd
import numpy as np


def distance(a, b):
    return np.linalg.norm(a - b, axis=1)


def extract_facial_features(clnf_file):

    df = pd.read_csv(clnf_file)
    df.columns = df.columns.str.strip()

    total_frames = len(df)

    df["success"] = pd.to_numeric(df["success"], errors="coerce")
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
        raise ValueError("Insufficient facial frames.")

    x = df[[f"x{i}" for i in range(68)]].to_numpy()
    y = df[[f"y{i}" for i in range(68)]].to_numpy()
    points = np.stack([x, y], axis=2)

    inter_eye = np.maximum(
        distance(points[:, 36], points[:, 45]), 1e-6
    )

    left_ear = (
        distance(points[:, 37], points[:, 41]) +
        distance(points[:, 38], points[:, 40])
    ) / (2 * np.maximum(distance(points[:, 36], points[:, 39]), 1e-6))

    right_ear = (
        distance(points[:, 43], points[:, 47]) +
        distance(points[:, 44], points[:, 46])
    ) / (2 * np.maximum(distance(points[:, 42], points[:, 45]), 1e-6))

    measurements = {
        "Left_EAR": left_ear,
        "Right_EAR": right_ear,
        "Average_EAR": (left_ear + right_ear) / 2,
        "Mouth_Aspect_Ratio": (
            distance(points[:, 61], points[:, 67]) +
            distance(points[:, 62], points[:, 66]) +
            distance(points[:, 63], points[:, 65])
        ) / (
            3 * np.maximum(distance(points[:, 60], points[:, 64]), 1e-6)
        ),
        "Normalized_Mouth_Width":
            distance(points[:, 48], points[:, 54]) / inter_eye,
        "Left_Brow_Eye_Distance":
            distance(points[:, 19:22].mean(axis=1),
                     points[:, 37:40].mean(axis=1)) / inter_eye,
        "Right_Brow_Eye_Distance":
            distance(points[:, 24:27].mean(axis=1),
                     points[:, 43:46].mean(axis=1)) / inter_eye
    }

    features = {
        "Valid_Frames": len(df),
        "Detection_Rate": len(df) / total_frames
    }

    for name, values in measurements.items():
        features[f"{name}_Mean"] = float(np.mean(values))
        features[f"{name}_Std"] = float(np.std(values))
        features[f"{name}_Q10"] = float(np.quantile(values, 0.10))
        features[f"{name}_Q90"] = float(np.quantile(values, 0.90))
        features[f"{name}_Movement"] = float(
            np.mean(np.abs(np.diff(values)))
        )

    return features
