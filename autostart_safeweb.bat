@echo off
REM SafeWebLK Auto-Startup Script
REM This script can be added to Windows startup folder to auto-start the server

echo SafeWebLK Auto-Startup
echo.

REM Change to script directory
cd /d "%~dp0"

REM Start in minimized window
start /min "SafeWebLK Backend" cmd /c start_safeweb.bat

echo SafeWebLK Backend started in background
echo Check system tray for the terminal window
timeout /t 3 /nobreak >nul
exit