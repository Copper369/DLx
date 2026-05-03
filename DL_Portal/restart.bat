@echo off
echo ========================================
echo   Restarting Deep Learning Lab
echo   Minecraft Theme Edition
echo ========================================
echo.
echo Stopping old server...
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak >nul
echo.
echo Starting new server...
echo.
python app.py
