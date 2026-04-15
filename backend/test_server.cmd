@echo off
REM Quick test script for backend API
REM Starts server and runs basic tests

echo.
echo ========================================================================
echo  Comic Book Sorter Backend - Quick Test
echo ========================================================================
echo.

echo Step 1: Starting backend server in background...
start /B C:\Users\ryair\AppData\Local\Python\bin\python.exe main.py

echo Waiting for server to start (5 seconds)...
timeout /t 5 /nobreak > nul

echo.
echo Step 2: Running API tests...
echo.

C:\Users\ryair\AppData\Local\Python\bin\python.exe test_api.py

echo.
echo Step 3: Stopping server...
taskkill /F /FI "WINDOWTITLE eq Comic Book Sorter*" 2>nul

echo.
echo ========================================================================
echo  Test Complete
echo ========================================================================
echo.
pause
