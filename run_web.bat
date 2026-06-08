@echo off
title PDF Header Adder - Web App
echo ============================================
echo     PDF Header Adder - Web App
echo ============================================
echo.
echo Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed!
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)
echo Python found!
echo.
echo Installing required packages...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install packages!
    pause
    exit /b 1
)
echo.
echo ============================================
echo Starting the web server...
echo Open your browser and go to:
echo     http://127.0.0.1:5000
echo ============================================
echo.
echo Press Ctrl+C to stop the server
echo.
python app.py
pause
