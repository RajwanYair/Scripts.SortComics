@echo off
REM Build script for Docker images (Windows)

echo Building Comic Book Sorter Docker Images...

REM Build backend
echo Building backend...
docker build -t comic-sorter-backend:latest ./backend
if %ERRORLEVEL% NEQ 0 (
    echo Failed to build backend image
    exit /b 1
)
echo [OK] Backend image built

REM Build frontend
echo Building frontend...
docker build -t comic-sorter-frontend:latest ./frontend
if %ERRORLEVEL% NEQ 0 (
    echo Failed to build frontend image
    exit /b 1
)
echo [OK] Frontend image built

echo.
echo Images built successfully!
echo.
echo To start services:
echo   docker-compose up -d
echo.
echo To view logs:
echo   docker-compose logs -f
