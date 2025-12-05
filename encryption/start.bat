@echo off
echo ===================================================
echo      SECURE MODEL LAUNCHER
echo ===================================================
echo.
echo [1/2] Checking and Installing Requirements...
pip install opencv-python onnxruntime numpy cryptography
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to install requirements.
    echo Please make sure Python is installed and added to PATH.
    pause
    exit /b
)

echo.
echo [2/2] Launching Secure Runner...
python run_with_password.py

echo.
echo Application closed.
pause
