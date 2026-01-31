@echo off
echo ========================================
echo Early Forest Fire Prediction System
echo ========================================
echo.

echo [1/3] Checking Python installation...
python --version
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)
echo.

echo [2/3] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.

echo [3/3] Starting the application...
echo.
echo ========================================
echo Application is starting...
echo.
echo Access the application at:
echo http://localhost:5000
echo.
echo Admin Credentials:
echo Username: admin
echo Password: admin123
echo ========================================
echo.

python app.py

pause
