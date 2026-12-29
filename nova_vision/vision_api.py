"""Optional OpenAI-compatible vision description client."""

import base64
import mimetypes
from pathlib import Path
from urllib.parse import urlparse

import requests


def describe_chart(image_path: str, base_url: str, api_key: str, model: str) -> str:
    """Send one selected study image to the user's chosen HTTPS vision provider."""
    base_url = base_url.strip().rstrip("/")
    api_key = api_key.strip()
    model = model.strip()

    if urlparse(base_url).scheme != "https" or not urlparse(base_url).netloc:
        raise ValueError("Use a valid HTTPS provider endpoint.")
    if not api_key or not model:
        raise ValueError("A model name and API key are required.")

    path = Path(image_path)
    if not path.is_file():
        raise FileNotFoundError("The selected image could not be found.")
    mime_type = mimetypes.guess_type(path.name)[0] or "image/png"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    payload = {
        "model": model,
        "temperature": 0.2,
        "max_tokens": 600,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": (
                    "Describe only visible features in this historical or simulated candlestick chart for education. "
                    "Mention apparent trend, possible support/resistance areas and any possible concave/convex formation. "
                    "Separate observations from uncertainty. Do not provide trade instructions, price targets, "
                    "profit probabilities or predictions."
                )},
                {"type": "image_url", "image_url": {"url": f"data:{mime_type};base64,{encoded}"}},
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
        content = response.json()["choices"][0]["message"]["content"]
    except requests.Timeout as exc:
        raise RuntimeError("The provider request timed out. Try again or check the provider status.") from exc
    except requests.RequestException as exc:
        raise RuntimeError("The provider rejected the request or could not be reached. Check the endpoint, model and API key.") from exc
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise RuntimeError("The provider returned an unexpected response format.") from exc

    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("The provider returned an empty description.")
    return content.strip()
