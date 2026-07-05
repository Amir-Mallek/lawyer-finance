@echo off
setlocal
cd /d %~dp0

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" "launch_windows.py"
) else (
    py -3 "launch_windows.py"
)