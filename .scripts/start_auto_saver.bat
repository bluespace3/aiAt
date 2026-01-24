@echo off
REM Auto-saver launcher script for Windows
REM This script starts the Python auto-saver in the background

cd /d "D:\code\py\aiAt"

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python not found. Please install Python and add it to PATH.
    pause
    exit /b 1
)

REM Start the auto-saver in background
start /B python ".scripts\auto_saver.py"

echo Auto-saver started successfully!
echo Check .scripts\auto_saver.log for status updates.
echo Press any key to close this window...
pause >nul