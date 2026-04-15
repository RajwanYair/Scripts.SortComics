@echo off
REM Run all tests - backend and frontend

echo ==========================================
echo Running Backend Tests (pytest)
echo ==========================================
cd backend
python -m pytest tests/ -v --tb=short --cov=. --cov-report=term-missing
if %ERRORLEVEL% NEQ 0 (
    echo Backend tests failed!
    exit /b 1
)
echo.
echo [OK] Backend tests passed
echo.

echo ==========================================
echo Running Frontend Tests (vitest)
echo ==========================================
cd ..\frontend
call npm test
if %ERRORLEVEL% NEQ 0 (
    echo Frontend tests failed!
    exit /b 1
)
echo.
echo [OK] Frontend tests passed
echo.

echo ==========================================
echo All Tests Passed! [OK]
echo ==========================================
