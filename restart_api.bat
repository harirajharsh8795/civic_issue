@echo off
echo 🚀 RESTARTING CIVIC API SERVER
echo ===============================

echo 🛑 Killing any existing processes...
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im uvicorn.exe >nul 2>&1

echo ⏰ Waiting 3 seconds...
timeout /t 3 /nobreak >nul

echo 🔥 Starting FastAPI server...
cd /d "%~dp0"
start "Civic API Server" cmd /c "uvicorn civic_api:app --host 0.0.0.0 --port 8000 & pause"

echo ✅ Server is starting in a new window!
echo 🌍 Your ngrok URL: https://48582ae0786a.ngrok-free.app
echo 📚 API Docs: https://48582ae0786a.ngrok-free.app/docs
echo.
pause