# NOVA VISION

**Version 1.0 — Educational Chart Study Desktop Application**

NOVA VISION is a desktop prototype for studying historical and simulated candlestick charts. It combines user-recorded observations with an optional AI vision description endpoint.

> **Scope:** Educational use only. V1.0 does not connect to brokerage accounts, monitor live broker windows, issue live trading instructions, execute trades, or estimate a probability of profit. Use historical, replayed, or simulated chart images only.

## V1.0 features

- Restrained PySide6 desktop interface with a chart preview that scales when the window is resized.
- Import PNG, JPG, JPEG, BMP and WEBP chart images.
- Record trend, Blow Zone shape, support/resistance reaction, candle context and volume context.
- Review manually selected observations against the documented Blow Zone method.
- Flag conflicting observations and unclear cases.
- Optional OpenAI-compatible vision endpoint for describing an uploaded historical/demo chart.
- Local rule-based analysis works without an API key.

## Requirements

- Python 3.10 or newer.
- Windows 10/11 recommended.
- Internet only when using a configured remote vision endpoint.

## Run from source

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

## Optional vision API

Copy `.env.example` to `.env` and configure an OpenAI-compatible vision service you are authorised to use:

```env
NOVA_VISION_API_BASE_URL=https://your-provider.example/v1
NOVA_VISION_API_KEY=your_secret_key
NOVA_VISION_MODEL=your-vision-model
```

The endpoint must support `/chat/completions` with image input via a base64 data URL. Provider formats, terms, age requirements, model capabilities and pricing vary. The selected image is sent to the configured provider when you request an AI description. Never commit `.env` or share your API key.

## Build a Windows executable

```powershell
pip install pyinstaller
pyinstaller --noconfirm --clean --windowed --name NovaVision app.py
```

The build will be in `dist\\NovaVision\\`. Add `--onefile` for a single-file build; startup may be slower.

## Project structure

```text
NOVA-VISION/
├── app.py
├── nova_vision/
│   ├── __init__.py
│   ├── analyzer.py
│   └── vision_api.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## Strategy notes

The current educational rule mapping records:

- Concave Blow Zone: bullish example in the described method.
- Convex Blow Zone: bearish example in the described method.
- Support with an observed upward bounce: bullish context.
- Resistance with an observed downward bounce: bearish context.
- Mixed observations: conflicting evidence; review rather than force a classification.

These are user-entered observations. The app does not automatically detect Blow Zones, support/resistance, trends or candlestick patterns. The selected options are not verified measurements or forecasts.

## Security and privacy

- API keys belong in a local `.env` file, never in source control.
- Remote AI analysis sends the selected image to the configured provider.
- Do not upload screenshots containing names, account identifiers, balances, credentials or other private information.
- This application has no broker integration or order-placement functionality.

## License

MIT License. See `LICENSE` if one is added to this repository.
