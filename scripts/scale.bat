@echo off
echo ===================================================
echo  Scaling API Service to 2 Instances
echo ===================================================
cd /d "%~dp0.."

echo Running docker compose scale command...
docker compose up -d --scale api=2

if %errorlevel% neq 0 (
    echo [ERROR] Failed to scale the api service.
    pause
    exit /b %errorlevel%
)

echo.
echo API service successfully scaled to 2 instances!
pause
