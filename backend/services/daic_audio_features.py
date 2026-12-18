import librosa
import numpy as np
import pandas as pd
from pathlib import Path

PARTICIPANTS = [
    303, 304, 305, 310, 312, 313,
    319, 320, 321, 325, 330, 338
]

results = []

for pid in PARTICIPANTS:
    audio_file = Path(
        f"datasets/raw/DAIC-WOZ/participants/{pid}_P/{pid}_AUDIO.wav"
    )

    if not audio_file.exists():
        print(f"Audio missing: {pid}")
        continue

    audio, sr = librosa.load(audio_file, sr=16000)

    mfcc = librosa.feature.mfcc(
        y=audio, sr=sr, n_mfcc=13
    )

    features = {
        "Participant_ID": pid,
        "MFCC_Mean": np.mean(mfcc),
        "MFCC_Std": np.std(mfcc),
        "RMS_Mean": np.mean(
            librosa.feature.rms(y=audio)
        ),
        "Zero_Crossing_Mean": np.mean(
            librosa.feature.zero_crossing_rate(audio)
        ),
        "Spectral_Centroid_Mean": np.mean(
            librosa.feature.spectral_centroid(y=audio, sr=sr)
        ),
        "Spectral_Bandwidth_Mean": np.mean(
            librosa.feature.spectral_bandwidth(y=audio, sr=sr)
        )
    }

    results.append(features)
    print(f"Processed participant {pid}")

output = Path("datasets/processed")
output.mkdir(parents=True, exist_ok=True)

df = pd.DataFrame(results)
df.to_csv(output / "daic_audio_participant_features.csv", index=False)

print("\nAudio feature extraction completed!")
print("Dataset shape:", df.shape)
print(df.head())