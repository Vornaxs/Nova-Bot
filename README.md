# NOVA VISION

**Private desktop edition — educational chart study**

NOVA VISION is a desktop application intended to run on your own computer. It reviews manually recorded observations from historical or simulated chart images and can optionally ask a vision model to describe the image.

It does not connect to brokerage accounts, monitor broker windows, execute trades, issue live trading instructions or estimate profit probabilities.

## Run on Windows

Install Python 3.10 or newer. Then:

1. Download this repository as a ZIP and extract it.
2. Double-click `run_nova_vision.bat`.
3. The launcher creates a local virtual environment, installs the desktop dependencies and starts the app.

You can also run it manually in PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-desktop.txt
python app.py
```

## Add your own vision API

The API fields are inside the application. Enter:
- Your provider's HTTPS API base URL (for an OpenAI-compatible chat completions endpoint).
- The exact vision model name supported by your provider.
- Your API key.

The key is held in the app's memory while it is open and cleared when the app closes. It is not written to disk, saved in the repository or included in Git commits. The selected chart image and key are sent to the provider when you press **Describe chart with AI**. Check your provider's privacy policy and pricing first.

Only use an endpoint you trust. This version expects an OpenAI-compatible `/chat/completions` API with image input. Not every provider or model supports this format.

## Analysis method

The manual review engine records:
- Market trend.
- Concave or convex Blow Zone shape.
- Support/resistance level and observed reaction.
- Candlestick context.
- Volume context.

The classifications are descriptive examples, not forecasts. The app does not automatically detect chart structures; the user records the observations. AI image descriptions can be wrong and should be checked manually.

## Privacy

- The desktop interface runs locally on your computer.
- Manual analysis does not require an internet connection.
- AI image description requires an internet connection and sends the selected image to your chosen provider.
- API credentials are not stored by the application.
- Avoid uploading screenshots containing personal identifiers, passwords or private account information.

## Project structure

```text
NOVA-BOT/
├── app.py
├── nova_vision/
│   ├── analyzer.py
│   └── vision_api.py
├── tests/
├── requirements-desktop.txt
└── run_nova_vision.bat
```

## License

MIT License. See `LICENSE`.
