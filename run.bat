@echo off
title Bing Automation Tool
cls

echo ================================
echo   STARTING BING AUTOMATION
echo ================================
echo.

REM Di chuyển tới thư mục chứa file bat
cd /d "%~dp0"

REM Kiểm tra Python
python --version
if errorlevel 1 (
    echo.
    echo [ERROR] Python chưa được cài hoặc chưa add PATH
    pause
    exit /b
)

REM Tạo venv nếu chưa tồn tại
if not exist "venv" (
    echo [INFO] Dang tao moi truong ao...
    python -m venv venv
)

REM Kích hoạt venv
call venv\Scripts\activate

REM Cài thư viện
echo [INFO] Dang cai thu vien...
pip install -r requirements.txt

REM Chạy tool
echo.
echo [INFO] Dang chay tool...
python bing_auto.py

echo.
echo ================================
echo   TOOL FINISHED
echo ================================
pause
