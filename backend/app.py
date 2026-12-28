
from flask import Flask, jsonify, request, g
from flask_cors import CORS
import joblib
import numpy as np
import requests
from pathlib import Path
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from functools import wraps
import tempfile
import os
import sqlite3
import re

from services.live_audio_features import extract_audio_features
from services.live_facial_features import extract_facial_features


app = Flask(__name__)

CORS(app, allow_headers=["Content-Type", "Authorization"])

app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024

# Use a permanent secret key from environment in deployment.
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "innerlens-development-secret-change-before-deployment"
)

serializer = URLSafeTimedSerializer(app.config["SECRET_KEY"])

# Database
INSTANCE_DIR = Path(__file__).resolve().parent / "instance"
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE = INSTANCE_DIR / "innerlens.db"

# Model
MODEL_PATH = Path(__file__).resolve().parent.parent / "models" / "fusion" / "multimodal_fusion_v2_model.joblib"
fusion = joblib.load(MODEL_PATH)

OPENFACE_BRIDGE_URL = "http://host.docker.internal:5002/process-video"


# ---------------- DATABASE ----------------

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_db()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


init_db()


# ---------------- AUTHENTICATION ----------------

def create_token(user_id):
    return serializer.dumps({"user_id": user_id}, salt="innerlens-auth")


def get_authenticated_user():
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        return None

    token = auth_header.split(" ", 1)[1].strip()

    try:
        data = serializer.loads(
            token,
            salt="innerlens-auth",
            max_age=60 * 60 * 24 * 7
        )

        connection = get_db()
        user = connection.execute(
            "SELECT id, name, email FROM users WHERE id = ?",
            (data["user_id"],)
        ).fetchone()
        connection.close()

        return dict(user) if user else None

    except (BadSignature, SignatureExpired, KeyError, TypeError):
        return None


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        user = get_authenticated_user()

        if not user:
            return jsonify({
                "status": "error",
                "error": "Please login to continue."
            }), 401

        g.current_user = user
        return function(*args, **kwargs)

    return wrapper


# ---------------- BASIC ROUTES ----------------

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "project": "InnerLens",
        "message": "InnerLens Backend is running!",
        "status": "success"
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"})


@app.route("/api/model-info", methods=["GET"])
def model_info():
    return jsonify({
        "project": "InnerLens",
        "model": "Multimodal Fusion V2",
        "modalities": ["text", "audio", "facial"],
        "status": "loaded"
    })


# ---------------- SIGN UP ----------------

@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({
            "status": "error",
            "error": "Please fill in all fields."
        }), 400

    if len(name) > 100:
        return jsonify({
            "status": "error",
            "error": "Name is too long."
        }), 400

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({
            "status": "error",
            "error": "Please enter a valid email address."
        }), 400

    if len(password) < 8:
        return jsonify({
            "status": "error",
            "error": "Password must be at least 8 characters."
        }), 400

    hashed_password = generate_password_hash(password)

    connection = get_db()

    try:
        cursor = connection.execute(
            """
            INSERT INTO users (name, email, password)
            VALUES (?, ?, ?)
            """,
            (name, email, hashed_password)
        )

        connection.commit()
        user_id = cursor.lastrowid

        token = create_token(user_id)

        return jsonify({
            "status": "success",
            "message": "Account created successfully.",
            "token": token,
            "user": {
                "id": user_id,
                "name": name,
                "email": email
            }
        }), 201

    except sqlite3.IntegrityError:
        return jsonify({
            "status": "error",
            "error": "An account with this email already exists."
        }), 409

    finally:
        connection.close()


# ---------------- LOGIN ----------------

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "status": "error",
            "error": "Please enter email and password."
        }), 400

    connection = get_db()

    user = connection.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    connection.close()

    if not user or not check_password_hash(user["password"], password):
        return jsonify({
            "status": "error",
            "error": "Invalid email or password."
        }), 401

    token = create_token(user["id"])

    return jsonify({
        "status": "success",
        "message": "Login successful.",
        "token": token,
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        }
    })


# ---------------- CURRENT USER ----------------

@app.route("/api/me", methods=["GET"])
@login_required
def current_user():
    return jsonify({
        "status": "success",
        "user": g.current_user
    })


# ---------------- LOGOUT ----------------

@app.route("/api/logout", methods=["POST"])
@login_required
def logout():
    # Client must discard its token after logout.
    return jsonify({
        "status": "success",
        "message": "Logout successful."
    })


# ---------------- MULTIMODAL PREDICTION ----------------

@app.route("/api/predict", methods=["POST"])
@login_required
def predict():
    temp_files = []

    try:
        text_input = request.form.get("text", "").strip()
        audio_file = request.files.get("audio")
        facial_video = request.files.get("facial_video")
        facial_file = request.files.get("facial")

        if not text_input:
            return jsonify({"error": "Please provide text."}), 400

        if not audio_file or not audio_file.filename:
            return jsonify({"error": "Please provide an audio recording."}), 400

        if not audio_file.filename.lower().endswith(
            (".wav", ".mp3", ".m4a", ".flac", ".webm", ".ogg")
        ):
            return jsonify({"error": "Unsupported audio format."}), 400

        # Save audio
        audio_suffix = Path(secure_filename(audio_file.filename)).suffix

        with tempfile.NamedTemporaryFile(delete=False, suffix=audio_suffix) as f:
            audio_path = f.name
            temp_files.append(audio_path)
            audio_file.save(audio_path)

        # Generate facial CSV using OpenFace
        if facial_video and facial_video.filename:
            video_name = secure_filename(facial_video.filename)

            video_response = requests.post(
                OPENFACE_BRIDGE_URL,
                files={
                    "video": (
                        video_name,
                        facial_video.stream,
                        facial_video.content_type
                    )
                },
                timeout=240
            )

            if video_response.status_code != 200:
                return jsonify({
                    "error": "OpenFace facial processing failed.",
                    "details": video_response.text[:2000]
                }), 500

            with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as f:
                facial_path = f.name
                temp_files.append(facial_path)
                f.write(video_response.content)

        # Backward compatibility: uploaded CLNF CSV
        elif facial_file and facial_file.filename:
            if not facial_file.filename.lower().endswith(".csv"):
                return jsonify({
                    "error": "Facial input must be a video or CLNF CSV."
                }), 400

            with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as f:
                facial_path = f.name
                temp_files.append(facial_path)
                facial_file.save(facial_path)

        else:
            return jsonify({
                "error": "Please provide a facial video recording."
            }), 400

        # Extract features
        audio_features = extract_audio_features(audio_path)
        facial_features = extract_facial_features(facial_path)

        audio_columns = fusion["feature_columns"]["audio"]
        facial_columns = fusion["feature_columns"]["facial"]

        audio_values = np.array(
            [[audio_features[col] for col in audio_columns]],
            dtype=float
        )

        facial_values = np.array(
            [[facial_features[col] for col in facial_columns]],
            dtype=float
        )

        # Model predictions
        text_probability = fusion["text_model"].predict_proba(
            [text_input]
        )[0][1]

        audio_probability = fusion["audio_model"].predict_proba(
            audio_values
        )[0][1]

        facial_probability = fusion["facial_model"].predict_proba(
            facial_values
        )[0][1]

        # Multimodal fusion
        weights = fusion["fusion_weights"]

        final_probability = (
            weights["text"] * text_probability
            + weights["audio"] * audio_probability
            + weights["facial"] * facial_probability
        )

        result = (
            "Elevated indicators"
            if final_probability >= fusion["threshold"]
            else "Lower indicators"
        )

        return jsonify({
            "status": "success",
            "project": "InnerLens",
            "screening_result": result,
            "risk_probability": round(float(final_probability) * 100, 2),
            "modality_scores": {
                "text": round(float(text_probability) * 100, 2),
                "audio": round(float(audio_probability) * 100, 2),
                "facial": round(float(facial_probability) * 100, 2)
            },
            "notice": "Experimental screening indicators only. Not a medical diagnosis."
        })

    except requests.RequestException as error:
        return jsonify({
            "error": "Could not connect to OpenFace service.",
            "details": str(error)
        }), 502

    except Exception as error:
        return jsonify({"error": str(error)}), 400

    finally:
        for path in temp_files:
            if os.path.exists(path):
                os.remove(path)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
