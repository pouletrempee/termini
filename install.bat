@echo off
title Termini Setup
echo -----------------------
echo Termini Installer
echo -----------------------
echo.

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] No Python found.
    echo Get it at python.org
    pause
    exit /b
)

echo Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Install failed.
    pause
    exit /b
)

echo.
echo -----------------------
echo Done!
echo -----------------------
echo.
echo Run: python main.py
echo.
pause
