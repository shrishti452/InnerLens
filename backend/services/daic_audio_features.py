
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

    base = Path(
        f"datasets/raw/DAIC-WOZ/participants/{pid}_P/{pid}"
    )

    audio_file = Path(str(base) + "_AUDIO.wav")
    transcript_file = Path(str(base) + "_TRANSCRIPT.csv")

    if not audio_file.exists() or not transcript_file.exists():
        print(f"Missing files for participant {pid}")
        continue

    try:
        # Load audio
        audio, sr = librosa.load(audio_file, sr=16000)

        # Read transcript
        transcript = pd.read_csv(transcript_file, sep="\t")

        # Select participant-only speech segments
        participant_rows = transcript[
            transcript["speaker"].str.strip() == "Participant"
        ]

        segments = []

        for _, row in participant_rows.iterrows():

            start = max(0, int(float(row["start_time"]) * sr))
            end = min(len(audio), int(float(row["stop_time"]) * sr))

            if end > start:
                segments.append(audio[start:end])

        if not segments:
            print(f"No participant speech found: {pid}")
            continue

        # Combine participant speech segments
        participant_audio = np.concatenate(segments)

        # Extract 13 MFCC coefficients
        mfcc = librosa.feature.mfcc(
            y=participant_audio,
            sr=sr,
            n_mfcc=13
        )

        features = {
            "Participant_ID": pid,
            "Participant_Speech_Duration": len(participant_audio) / sr
        }

        # Individual MFCC mean and standard deviation
        for i in range(13):
            features[f"MFCC_{i+1}_Mean"] = np.mean(mfcc[i])
            features[f"MFCC_{i+1}_Std"] = np.std(mfcc[i])

        # Other audio features
        features["RMS_Mean"] = np.mean(
            librosa.feature.rms(y=participant_audio)
        )

        features["Zero_Crossing_Mean"] = np.mean(
            librosa.feature.zero_crossing_rate(participant_audio)
        )

        features["Spectral_Centroid_Mean"] = np.mean(
            librosa.feature.spectral_centroid(
                y=participant_audio, sr=sr
            )
        )

        features["Spectral_Bandwidth_Mean"] = np.mean(
            librosa.feature.spectral_bandwidth(
                y=participant_audio, sr=sr
            )
        )

        results.append(features)

        print(
            f"Processed {pid}: "
            f"{len(segments)} participant segments"
        )

    except Exception as e:
        print(f"Error processing {pid}: {e}")

# Save output
output = Path("datasets/processed")
output.mkdir(parents=True, exist_ok=True)

df = pd.DataFrame(results)

df.to_csv(
    output / "daic_audio_participant_features.csv",
    index=False
)

print("\nParticipant-only audio extraction completed!")
print("Dataset shape:", df.shape)
print(df.head())
