@echo off
REM ============================================================================
REM Add Python to System PATH - Comic Book Sorter
REM ============================================================================
REM This script adds the Python installation directory to the system PATH
REM so you can run "python" from any command prompt without the full path.
REM 
REM REQUIRES ADMINISTRATOR PRIVILEGES
REM Right-click this file and select "Run as administrator"
REM ============================================================================

echo.
echo ========================================================================
echo  Adding Python to System PATH
echo ========================================================================
echo.

REM Detect Python installation path
set PYTHON_PATH=C:\Users\ryair\AppData\Local\Python\bin

REM Check if Python exists at this path
if not exist "%PYTHON_PATH%\python.exe" (
    echo ERROR: Python not found at %PYTHON_PATH%
    echo Please update PYTHON_PATH in this script to match your installation.
    echo.
    pause
    exit /b 1
)

echo Found Python at: %PYTHON_PATH%
echo.

REM Add to system PATH (requires admin privileges)
echo Adding to system PATH...
setx /M PATH "%PATH%;%PYTHON_PATH%" >nul 2>&1

if %ERRORLEVEL% EQU 0 (
    echo.
    echo SUCCESS! Python has been added to system PATH.
    echo.
    echo IMPORTANT: You must restart your command prompt for changes to take effect.
    echo Close all cmd/PowerShell windows and open a new one.
    echo.
    echo After restarting, test with: python --version
    echo.
) else (
    echo.
    echo ERROR: Failed to update PATH. This script requires administrator privileges.
    echo Right-click this file and select "Run as administrator"
    echo.
)

pause
