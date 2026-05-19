@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo.
echo =============================================
echo   MedTest Studio - 启动中...
echo =============================================

"C:\Users\21567\AppData\Local\Programs\Python\Python311\python.exe" web_app.py

pause
