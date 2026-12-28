
import librosa
import numpy as np


def extract_audio_features(audio_path):
    audio, sr = librosa.load(audio_path, sr=16000, mono=True)

    if len(audio) == 0:
        raise ValueError("Audio file is empty.")

    mfcc = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)

    features = {
        "Participant_Speech_Duration": len(audio) / sr
    }

    for i in range(13):
        features[f"MFCC_{i+1}_Mean"] = float(np.mean(mfcc[i]))
        features[f"MFCC_{i+1}_Std"] = float(np.std(mfcc[i]))

    features["RMS_Mean"] = float(np.mean(
        librosa.feature.rms(y=audio)
    ))

    features["Zero_Crossing_Mean"] = float(np.mean(
        librosa.feature.zero_crossing_rate(audio)
    ))

    features["Spectral_Centroid_Mean"] = float(np.mean(
        librosa.feature.spectral_centroid(y=audio, sr=sr)
    ))

    features["Spectral_Bandwidth_Mean"] = float(np.mean(
        librosa.feature.spectral_bandwidth(y=audio, sr=sr)
    ))

    return features
