@echo off
REM UniqGuru STT Launch Script for Windows

cd /d "%~dp0"

echo ==========================================
echo   UniqGuru AI ToolBox - Voice-to-Text
echo ==========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo ERROR: Virtual environment not found!
    echo Please run: python -m venv venv
    echo Then: venv\Scripts\activate
    echo Then: pip install -r requirements.txt
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Launch application
python main.py

REM Deactivate on exit
call venv\Scripts\deactivate.bat

pause
