@echo off
echo ===================================================
echo  Stopping kompos-app services...
echo ===================================================
cd /d "%~dp0.."
docker compose down
if %errorlevel% neq 0 (
    echo [ERROR] Failed to stop Docker containers.
    pause
    exit /b %errorlevel%
)
echo.
echo Services stopped successfully.
pause
