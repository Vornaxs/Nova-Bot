@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Creating NOVA VISION environment...
    py -3 -m venv .venv
    if errorlevel 1 goto failed
)

echo Installing or checking desktop requirements...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements-desktop.txt
if errorlevel 1 goto failed

echo Starting NOVA VISION...
".venv\Scripts\python.exe" app.py
if errorlevel 1 goto failed
exit /b 0

:failed
echo.
echo NOVA VISION could not start. Check that Python 3.10+ is installed and available as "py".
pause
exit /b 1
