
from pathlib import Path

import librosa
import numpy as np
import pandas as pd


# Project root directory
ROOT = Path(__file__).resolve().parents[2]

# Dataset location
DATASET_PATH = ROOT / "datasets" / "raw" / "RAVDESS"

# Output location
OUTPUT_DIR = ROOT / "datasets" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "ravdess_audio_features.csv"


# RAVDESS emotion labels
EMOTIONS = {
    "01": "neutral",
    "02": "calm",
    "03": "happy",
    "04": "sad",
    "05": "angry",
    "06": "fearful",
    "07": "disgust",
    "08": "surprised"
}


def extract_features(file_path):
    audio, sample_rate = librosa.load(
        file_path,
        sr=16000,
        mono=True
    )

    mfcc = librosa.feature.mfcc(
        y=audio,
        sr=sample_rate,
        n_mfcc=40
    )

    chroma = librosa.feature.chroma_stft(
        y=audio,
        sr=sample_rate
    )

    spectral_centroid = librosa.feature.spectral_centroid(
        y=audio,
        sr=sample_rate
    )

    spectral_bandwidth = librosa.feature.spectral_bandwidth(
        y=audio,
        sr=sample_rate
    )

    zero_crossing = librosa.feature.zero_crossing_rate(audio)
    rms = librosa.feature.rms(y=audio)

    features = {}

    for i in range(40):
        features[f"mfcc_{i+1}_mean"] = np.mean(mfcc[i])
        features[f"mfcc_{i+1}_std"] = np.std(mfcc[i])

    features["chroma_mean"] = np.mean(chroma)
    features["spectral_centroid_mean"] = np.mean(spectral_centroid)
    features["spectral_bandwidth_mean"] = np.mean(spectral_bandwidth)
    features["zero_crossing_mean"] = np.mean(zero_crossing)
    features["rms_mean"] = np.mean(rms)

    return features


def main():
    audio_files = list(DATASET_PATH.rglob("*.wav"))

    print("Total audio files found:", len(audio_files))

    results = []

    for index, file_path in enumerate(audio_files, start=1):
        try:
            metadata = file_path.stem.split("-")

            emotion_code = metadata[2]
            actor_id = metadata[6]

            features = extract_features(file_path)

            features["emotion"] = EMOTIONS[emotion_code]
            features["actor_id"] = actor_id
            features["filename"] = file_path.name

            results.append(features)

            if index % 50 == 0:
                print(f"Processed {index}/{len(audio_files)} files")

        except Exception as error:
            print(f"Error processing {file_path.name}: {error}")

    dataframe = pd.DataFrame(results)
    dataframe.to_csv(OUTPUT_FILE, index=False)

    print("\nFeature extraction completed!")
    print("Successfully processed:", len(dataframe))
    print("Saved at:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
