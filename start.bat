@echo off
echo ========================================
echo Medicine Inventory System - Launcher
echo ========================================
echo.

REM Activate virtual environment
call medicine_env\Scripts\activate.bat

echo [1/2] Starting Backend Server...
start "Backend Server" cmd /k "python backend/app.py"

echo [2/2] Waiting 5 seconds for backend to initialize...
timeout /t 5 /nobreak >nul

echo [2/2] Starting Frontend Dashboard...
start "Frontend Dashboard" cmd /k "streamlit run frontend/dashboard.py"

echo.
echo ========================================
echo Both servers are starting!
echo Backend: http://localhost:5000
echo Frontend: Will open in browser automatically
echo ========================================
echo.
echo Press any key to close this window...
pause >nul