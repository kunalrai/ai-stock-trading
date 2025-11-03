@echo off
echo ================================
echo AI Stock Trading Dashboard Setup
echo ================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

echo Python version:
python --version
echo.

REM Check if pip is available
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: pip is not available
    echo Please ensure pip is installed with Python
    pause
    exit /b 1
)

echo Installing required packages...
echo --------------------------------
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo ERROR: Failed to install packages
    echo Please check your internet connection and try again
    pause
    exit /b 1
)

echo.
echo Installation completed successfully!
echo.

REM Check if .env file exists
if not exist .env (
    echo WARNING: .env file not found
    echo Please create .env file with your Finnhub API key:
    echo.
    echo FINNHUB_API_KEY=your_api_key_here
    echo FLASK_ENV=development
    echo FLASK_DEBUG=True
    echo.
    echo Get your free API key at: https://finnhub.io/register
    echo.
)

echo Setup completed! 
echo.
echo To start the application:
echo 1. Add your Finnhub API key to .env file
echo 2. Run: python app.py
echo 3. Open browser to: http://localhost:5000
echo.

pause