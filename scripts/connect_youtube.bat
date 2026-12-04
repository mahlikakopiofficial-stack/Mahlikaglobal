@echo off
cd /d "%~dp0\.."
if not exist .venv\Scripts\activate.bat (echo Run setup_windows.bat first. & pause & exit /b 1)
call .venv\Scripts\activate
python -m scripts.connect_youtube
pause
