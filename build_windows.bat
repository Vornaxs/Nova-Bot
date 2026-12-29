@echo off
setlocal
cd /d "%~dp0"

echo Building NOVA VISION for Windows...
py -3 -m pip install --upgrade pip
if errorlevel 1 goto failed
py -3 -m pip install -r requirements-desktop.txt pyinstaller pillow
if errorlevel 1 goto failed
py -3 tools\make_icon.py
if errorlevel 1 goto failed
py -3 -m unittest discover -s tests -v
if errorlevel 1 goto failed
py -3 -m PyInstaller --noconfirm --clean --windowed --onefile --name "NOVA VISION" --icon "build\nova-vision.ico" app.py
if errorlevel 1 goto failed

echo.
echo Build complete: dist\NOVA VISION.exe
pause
exit /b 0

:failed
echo.
echo Build failed. Read the error above.
pause
exit /b 1
