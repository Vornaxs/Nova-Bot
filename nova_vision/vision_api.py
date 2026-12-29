"""Optional OpenAI-compatible vision description client."""

import base64
import mimetypes
import os
from pathlib import Path

import requests


def describe_chart(image_path: str) -> str:
    """Describe an uploaded historical/demo chart using an optional configured endpoint."""
    base_url = os.getenv("NOVA_VISION_API_BASE_URL", "").strip().rstrip("/")
    api_key = os.getenv("NOVA_VISION_API_KEY", "").strip()
    model = os.getenv("NOVA_VISION_MODEL", "").strip()
    if not base_url or not api_key or not model:
        raise RuntimeError("Vision API is not configured. Add the endpoint, model and key to your local .env file.")

    path = Path(image_path)
    mime_type = mimetypes.guess_type(path.name)[0] or "image/png"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    url = f"{base_url}/chat/completions"
    payload = {
        "model": model,
        "temperature": 0.2,
        "max_tokens": 500,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": (
                    "Describe only visible features in this historical or simulated candlestick chart for education. "
                    "Mention whether the trend appears upward, downward or unclear; any visible support/resistance "
                    "areas; and any obvious concave/convex formation. Do not give buy/sell instructions, price targets, "
                    "profit probabilities or predictions. State uncertainty and image limitations."
                )},
                {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{encoded}"}},
            ],
        }],
    }
    response = requests.post(
        url,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=45,
    )
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]
