
import pandas as pd
from pathlib import Path

participants = [303, 304, 305, 310, 312, 313,
                319, 320, 321, 325, 330, 338]

base = Path("datasets/raw/DAIC-WOZ/participants")

labels = pd.read_csv(
    "datasets/raw/DAIC-WOZ/train_split_Depression_AVEC2017.csv"
)

for pid in participants:
    folder = base / f"{pid}_P"

    row = labels[labels["Participant_ID"] == pid]

    if row.empty:
        print(pid, "LABEL MISSING")
        continue

    transcripts = list(folder.glob("*TRANSCRIPT*"))
    audio = list(folder.glob("*AUDIO*"))

    print(
        pid,
        "| Label:", int(row.iloc[0]["PHQ8_Binary"]),
        "| Folder:", folder.exists(),
        "| Transcript:", bool(transcripts),
        "| Audio:", bool(audio)
    )
