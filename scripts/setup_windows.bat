@echo off
setlocal
cd /d "%~dp0\.."
where py >nul 2>nul
if errorlevel 1 (echo Python 3.11 or newer is required. Install from https://www.python.org/downloads/ & pause & exit /b 1)
py -3 -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist .env copy .env.example .env
if not exist data mkdir data
echo Setup complete. Run scripts\start_windows.bat
pause
