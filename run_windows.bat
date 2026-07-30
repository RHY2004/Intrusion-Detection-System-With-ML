@echo off
REM ========================================
REM IDS Dashboard Startup Script for Windows
REM Run this script as Administrator
REM ========================================

echo.
echo ===================================
echo IDS Dashboard - Windows Launcher
echo ===================================
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: This script must be run as Administrator!
    echo.
    echo Please:
    echo 1. Right-click on this script
    echo 2. Select "Run as Administrator"
    echo.
    pause
    exit /b 1
)

echo [*] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ and add it to PATH
    pause
    exit /b 1
)

echo [+] Python found!
echo.
echo [*] Checking for uploads directory...
if not exist uploads (
    echo [+] Creating uploads directory...
    mkdir uploads
)

echo.
echo [*] Installing/Updating dependencies...
pip install -q -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [+] Dependencies installed!
echo.
echo ===================================
echo Starting IDS Dashboard...
echo ===================================
echo.
echo [*] Server will start on: http://localhost:5000
echo [*] Press Ctrl+C to stop the server
echo.

python app.py
