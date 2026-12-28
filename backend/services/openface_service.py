import os
import subprocess
import tempfile
from pathlib import Path


OPENFACE_PATH = os.environ.get("OPENFACE_PATH")


def generate_clnf_csv(video_path, output_dir):
    if not OPENFACE_PATH:
        raise RuntimeError("OPENFACE_PATH is not configured.")

    executable = Path(OPENFACE_PATH)

    if not executable.exists():
        raise FileNotFoundError(
            f"OpenFace executable not found: {executable}"
        )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    command = [
        str(executable),
        "-f", str(video_path),
        "-out_dir", str(output_dir)
    ]

    process = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=180
    )

    if process.returncode != 0:
        raise RuntimeError(
            process.stderr or process.stdout or "OpenFace processing failed."
        )

    csv_files = list(output_dir.glob("*.csv"))

    if not csv_files:
        raise RuntimeError("OpenFace did not generate a CLNF CSV file.")

    return csv_files[0]