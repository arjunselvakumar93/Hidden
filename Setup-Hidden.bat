@echo off
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo Install Python 3.11 or 3.12 and add it to PATH, then run this setup again.
  pause
  exit /b 1
)
python -m scripts.presentation_setup
pause
