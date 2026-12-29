# NOVA VISION

**Private Windows desktop edition — educational chart study**

NOVA VISION is a desktop application for reviewing manually recorded observations from historical or simulated chart images. It includes an optional AI image-description request to an OpenAI-compatible vision provider.

It does not connect to brokerage accounts, monitor broker windows, execute trades, issue live trading instructions or estimate profit probabilities.

## Download the Windows executable

The repository builds a Windows executable automatically with GitHub Actions.

1. Open the repository's **Actions** tab.
2. Select **Build NOVA VISION for Windows**.
3. Open the latest successful run.
4. Download the **NOVA-VISION-Windows** artifact.
5. Extract the downloaded ZIP and run `NOVA VISION.exe`.

The executable is unsigned, so Windows SmartScreen may show an unknown-publisher warning. Only run builds you have downloaded from this repository and inspected.

## Build it yourself

On Windows with Python 3.10 or newer:

1. Download and extract this repository.
2. Double-click `build_windows.bat`.
3. When the build finishes, find the executable at `dist\NOVA VISION.exe`.

The build script installs the required packages, creates the custom icon, runs the unit tests and packages the app with PyInstaller.

## Add your own vision API

The API fields are inside the application. Enter:
- Your provider's HTTPS API base URL (OpenAI-compatible chat completions endpoint).
- The exact vision model name supported by your provider.
- Your API key.

The key is held in the app's memory while it is open and cleared when the app closes. It is not written to disk, saved in the repository or included in Git commits. The selected chart image and key are sent to the provider when you press **Describe chart with AI**. Check your provider's privacy policy and pricing first.

Only use an endpoint you trust. This version expects an OpenAI-compatible `/chat/completions` API with image input. Not every provider or model supports this format.

## Analysis method

The manual review engine records market trend, concave or convex Blow Zone shape, support/resistance level and reaction, candlestick context, and volume context.

The classifications are descriptive examples, not forecasts. The app does not automatically detect chart structures; the user records observations. AI image descriptions can be wrong and should be checked manually.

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
├── tools/
│   └── make_icon.py
├── tests/
├── requirements-desktop.txt
└── build_windows.bat
```

## License

MIT License. See `LICENSE`.
