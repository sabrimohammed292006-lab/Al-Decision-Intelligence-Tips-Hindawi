@echo off
cd /d "%~dp0"
echo [1/4] Checking Python...
py -3.11 --version
if errorlevel 1 (
  echo Python 3.11 is recommended. Install it from https://www.python.org/downloads/
  pause
  exit /b 1
)
echo [2/4] Creating virtual environment...
py -3.11 -m venv .venv
call .venv\Scripts\activate
echo [3/4] Updating pip...
python -m pip install --upgrade pip
echo [4/4] Installing requirements...
pip install -r requirements.txt
if errorlevel 1 (
  echo Installation failed. Check the error above.
  pause
  exit /b 1
)
if not exist ".env" copy ".env.example" ".env"
echo.
echo Setup completed. Now make sure Ollama is running and the model is installed.
echo Then run run_windows.bat
pause
