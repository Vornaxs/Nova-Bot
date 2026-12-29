# NOVA VISION

**Version 1.0 — Educational chart-study website**

NOVA VISION is a small web workspace for reviewing historical, replayed or simulated chart images. It combines manually recorded observations with an optional AI image description.

> **Scope:** NOVA VISION does not connect to broker accounts, monitor live broker windows, execute trades, issue live trading instructions or estimate profit probabilities.

## What works

- Browser-based interface with responsive chart image preview.
- Upload PNG, JPG, JPEG, WEBP or BMP images (maximum 8 MB).
- Record trend, Blow Zone shape, support/resistance reaction, candle context and volume context.
- Review the selected observations using the documented rule mapping.
- Optional AI image description through a server-configured OpenAI-compatible HTTPS endpoint.
- The API key is entered per request, used in memory for that request and not saved by this application.

The observations are entered by the user. The website does not automatically detect Blow Zones, trends, support/resistance or candlestick patterns.

## Run locally

Requires Python 3.10 or newer.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python web_app.py
```

Open `http://127.0.0.1:5000`.

## Configure the vision provider

The site owner configures the trusted provider endpoint on the server. Do not let visitors choose arbitrary endpoint URLs on a public deployment.

Create a local `.env` file from `.env.example` and set:

```env
NOVA_VISION_API_BASE_URL=https://your-provider.example/v1
```

The endpoint must support an OpenAI-compatible `/chat/completions` route with image input. Visitors enter their own API key and model name in the page. The key is not written to disk or retained between requests. The selected image and key are sent to the configured provider when the user requests a description.

Use HTTPS in production. Provider pricing, terms, model support and age requirements vary. Never commit API keys or the `.env` file.

## Deploy to Render

The repository includes a `render.yaml` Blueprint. Use the deployment link below to import this repository into Render:

[Deploy NOVA VISION on Render](https://render.com/deploy?repo=https://github.com/Vornaxs/Nova-Bot)

Render will ask you to sign in, review the Blueprint and create the web service. Set `NOVA_VISION_API_BASE_URL` to a trusted HTTPS OpenAI-compatible provider endpoint when prompted. Do not paste an API key into the repository or commit it to GitHub.

The public URL is assigned by Render after the deployment succeeds. The first deployment and any free-tier service availability are controlled by Render; this repository change does not itself publish the site.

## Project structure

```text
NOVA-VISION/
├── web_app.py
├── templates/
│   └── index.html
├── static/
│   ├── app.js
│   └── style.css
├── nova_vision/
│   └── analyzer.py
├── tests/
├── .env.example
└── requirements.txt
```

## Privacy and limitations

- The server does not intentionally persist uploaded images or API keys.
- The selected image and API key are transmitted to the configured vision provider when AI description is requested.
- Do not upload screenshots containing names, credentials, account identifiers, balances or other private information.
- AI image descriptions may be wrong. Verify all observations manually.
- This is an educational chart-study tool, not financial advice or a trading system.

## License

MIT License. See `LICENSE`.
