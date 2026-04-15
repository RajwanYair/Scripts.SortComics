@echo off
REM Start Comic Book Sorter Web API Backend
REM v2.1.0

echo.
echo ========================================================================
echo  Comic Book Sorter Web API Backend
echo  v2.1.0
echo ========================================================================
echo.

REM Check if .env exists
if not exist .env (
    echo WARNING: .env file not found. Creating from .env.example...
    copy .env.example .env
    echo.
    echo Please edit .env file with your settings before continuing.
    pause
    exit /b 1
)

echo Starting FastAPI server...
echo.
echo API will be available at:
echo   - API: http://localhost:8000
echo   - Docs: http://localhost:8000/docs
echo   - ReDoc: http://localhost:8000/redoc
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start the server
C:\Users\ryair\AppData\Local\Python\bin\python.exe main.py
