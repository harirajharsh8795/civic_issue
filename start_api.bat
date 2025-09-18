@echo off
title Civic API Server
color 0A

echo =====================================
echo    CIVIC ISSUE REPORTING API
echo =====================================
echo.
echo Starting server...
echo.

cd /d "%~dp0"
python start_api.py

echo.
echo Server stopped. Press any key to exit...
pause > nul