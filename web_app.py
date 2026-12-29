"""NOVA VISION web server. User API keys are used per request and never persisted."""
import base64
import mimetypes
import os

import requests
from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from nova_vision.analyzer import StudyInputs, analyze

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp"}


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/api/review")
def review():
    data = request.get_json(silent=True) or {}
    try:
        inputs = StudyInputs(
            trend=str(data.get("trend", "Unclear")),
            blow_zone_shape=str(data.get("shape", "Unclear")),
            level=str(data.get("level", "None")),
            reaction=str(data.get("reaction", "Not confirmed")),
            candle_confirmation=str(data.get("candle", "None")),
            volume_context=str(data.get("volume", "Not checked")),
        )
        return jsonify(analyze(inputs))
    except Exception:
        return jsonify({"error": "Could not review those observations."}), 400


@app.post("/api/describe")
def describe():
    image = request.files.get("image")
    api_key = (request.form.get("api_key") or "").strip()
    model = (request.form.get("model") or "").strip()
    base_url = os.getenv("NOVA_VISION_API_BASE_URL", "").strip().rstrip("/")

    if image is None or not image.filename:
        return jsonify({"error": "Choose a chart image first."}), 400
    extension = image.filename.rsplit(".", 1)[-1].lower() if "." in image.filename else ""
    if extension not in ALLOWED_EXTENSIONS:
        return jsonify({"error": "Use PNG, JPG, JPEG or WEBP images."}), 400
    if not api_key or not model:
        return jsonify({"error": "Enter your API key and model name."}), 400
    if not base_url.startswith("https://"):
        return jsonify({"error": "The site owner must configure a trusted HTTPS vision API endpoint."}), 503

    raw = image.read()
    if not raw:
        return jsonify({"error": "The selected image is empty."}), 400
    mime = mimetypes.guess_type(secure_filename(image.filename))[0] or "image/png"
    encoded = base64.b64encode(raw).decode("ascii")
    payload = {
        "model": model,
        "temperature": 0.2,
        "max_tokens": 500,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": (
                    "Describe only visible features in this historical, replayed or simulated candlestick chart. "
                    "Mention apparent trend, visible support/resistance areas and possible concave/convex shapes. "
                    "Do not provide trade instructions, price targets, profit probabilities or predictions. "
                    "State uncertainty and image limitations."
                )},
                {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{encoded}"}},
            ],
        }],
    }
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json=payload,
            timeout=45,
        )
        response.raise_for_status()
        description = response.json()["choices"][0]["message"]["content"]
        if not isinstance(description, str):
            raise ValueError("Unexpected response from vision provider.")
        return jsonify({"description": description})
    except requests.RequestException:
        return jsonify({"error": "The vision provider could not be reached or rejected the request. Check the model, key and provider status."}), 502
    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "The provider returned an unexpected response format."}), 502


@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "Image is too large. Maximum size is 8 MB."}), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
