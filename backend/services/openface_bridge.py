import os
import subprocess
import tempfile
from pathlib import Path
from flask import Flask, request, jsonify

app = Flask(__name__)

OPENFACE_PATH = os.environ.get("OPENFACE_PATH")

app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024


@app.route("/process-video", methods=["POST"])
def process_video():
    if not OPENFACE_PATH or not Path(OPENFACE_PATH).exists():
        return jsonify({"error": "OpenFace executable not found"}), 500

    video = request.files.get("video")

    if not video:
        return jsonify({"error": "Video file required"}), 400

    with tempfile.TemporaryDirectory() as temp_dir:
        video_suffix = Path(video.filename).suffix or ".webm"
        video_path = Path(temp_dir) / f"recording{video_suffix}"
        output_dir = Path(temp_dir) / "output"
        output_dir.mkdir()

        video.save(video_path)

        command = [
            OPENFACE_PATH,
            "-f", str(video_path),
            "-out_dir", str(output_dir)
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=180
        )

        csv_files = list(output_dir.glob("*.csv"))

        if result.returncode != 0 or not csv_files:
            return jsonify({
                "error": "OpenFace processing failed",
                "details": result.stderr[-2000:]
            }), 500

        with open(csv_files[0], "rb") as file:
            csv_data = file.read()

        from flask import send_file
        import io

        return send_file(
            io.BytesIO(csv_data),
            mimetype="text/csv",
            download_name="facial_features.csv"
        )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002)