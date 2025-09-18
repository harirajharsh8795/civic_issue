@echo off
title Get Public URL for Civic API
color 0B

echo ==========================================
echo    CIVIC API - PUBLIC URL GENERATOR
echo ==========================================
echo.
echo Step 1: Starting FastAPI Server...
echo.

start "FastAPI Server" cmd /k "cd /d %~dp0 & C:\Users\HP\anaconda3\envs\civic_env\python.exe -m uvicorn civic_api:app --host 0.0.0.0 --port 8000"

echo Waiting for server to start...
timeout /t 10 /nobreak > nul

echo.
echo Step 2: Creating ngrok tunnel...
echo.

echo If this is your first time using ngrok:
echo 1. Go to: https://dashboard.ngrok.com/signup
echo 2. Sign up for free account
echo 3. Get your authtoken from: https://dashboard.ngrok.com/get-started/your-authtoken
echo 4. Run: ngrok authtoken YOUR_TOKEN
echo.

echo Starting ngrok tunnel...
start "Ngrok Tunnel" cmd /k "ngrok http 8000"

echo.
echo ==========================================
echo    INSTRUCTIONS:
echo ==========================================
echo 1. Wait for both windows to finish loading
echo 2. In the ngrok window, look for the line:
echo    "Forwarding  https://xxxx-xx-xx-xx-xx.ngrok-free.app -> http://localhost:8000"
echo 3. Copy the https://xxxx-xx-xx-xx-xx.ngrok-free.app URL
echo 4. Share that URL with your teammates!
echo.
echo Your public endpoints will be:
echo    https://YOUR-NGROK-URL.ngrok-free.app/docs
echo    https://YOUR-NGROK-URL.ngrok-free.app/api/v1/issues/report
echo.
echo ==========================================

pause