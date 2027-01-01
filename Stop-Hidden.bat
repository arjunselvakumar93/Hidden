@echo off
cd /d "%~dp0"
if not exist ".tools\presentation-python.txt" (
  echo No presentation setup found.
  exit /b 0
)
set /p "HIDDEN_PYTHON="<".tools\presentation-python.txt"
if not exist "%HIDDEN_PYTHON%" (
  echo The presentation Python environment is missing.
  pause
  exit /b 1
)
"%HIDDEN_PYTHON%" -m scripts.presentation_control stop
if errorlevel 1 pause
