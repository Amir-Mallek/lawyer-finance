@echo off
setlocal
cd /d %~dp0

if not exist ".venv\Scripts\python.exe" (
    echo Create and activate the virtual environment first.
    exit /b 1
)

".venv\Scripts\python.exe" -m pip install -r requirements.txt
".venv\Scripts\python.exe" build_windows.py