@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo لم يتم العثور على البيئة الافتراضية.
  echo شغّل setup_windows.bat أولاً.
  pause
  exit /b 1
)
call .venv\Scripts\activate
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
pause
