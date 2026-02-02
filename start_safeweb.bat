@echo off
echo Starting SafeWebLK Backend Server...
echo.

cd /d "%~dp0backend"

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

REM Check if required packages are installed
python -c "import flask, flask_cors, cv2, numpy, joblib, sklearn" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing required packages...
    pip install flask flask-cors opencv-python numpy joblib scikit-learn tldextract
)

REM Start the Flask server
echo Starting Flask server on http://127.0.0.1:5000
echo.
echo SafeWebLK Backend is now running!
echo You can now use the browser extension.
echo.
echo Press Ctrl+C to stop the server
echo.
python app.py

pause