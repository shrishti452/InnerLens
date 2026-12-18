
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)

# Enable communication with frontend
CORS(app)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "project": "InnerLens",
        "message": "InnerLens Backend is running!",
        "status": "success"
    })


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
