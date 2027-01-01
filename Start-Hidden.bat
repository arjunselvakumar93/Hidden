@echo off
cd /d "%~dp0"
if not exist ".tools\presentation-python.txt" (
  echo Run Setup-Hidden.ps1 in PowerShell first.
  pause
  exit /b 1
)
set /p "HIDDEN_PYTHON="<".tools\presentation-python.txt"
if not exist "%HIDDEN_PYTHON%" (
  echo The presentation Python environment is missing. Run Setup-Hidden.ps1 again.
  pause
  exit /b 1
)
"%HIDDEN_PYTHON%" -m scripts.presentation_control start
if errorlevel 1 pause
