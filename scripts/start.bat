@echo off
echo ===================================================
echo  Starting kompos-app (Docker Multi-Container)
echo ===================================================
cd /d "%~dp0.."
docker compose up -d --build
if %errorlevel% neq 0 (
    echo [ERROR] Failed to start Docker containers.
    pause
    exit /b %errorlevel%
)
echo.
echo Services started successfully!
echo Access Web App (Indonesian Dashboard) at: http://localhost:8000
echo (Note: API and Database services are running securely in the internal network)
pause
