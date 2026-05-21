@echo off
echo ===================================================
echo  Backing up PostgreSQL Volume (db-data)
echo ===================================================
cd /d "%~dp0.."

echo Checking if database container (kompos-db) exists and is running...
docker ps -q -f name=kompos-db > temp_id.txt
set /p CONTAINER_ID=<temp_id.txt
del temp_id.txt

if "%CONTAINER_ID%"=="" (
    echo [ERROR] The database container 'kompos-db' is not running.
    echo Please run scripts\start.bat to spin up the application before running a backup.
    pause
    exit /b 1
)

echo Creating backup tarball backup\barangdb-backup.tar.gz...
docker run --rm --volumes-from kompos-db -v "%cd%\backup:/backup_dest" alpine tar -czf /backup_dest/barangdb-backup.tar.gz -C /var/lib/postgresql/data .

if %errorlevel% neq 0 (
    echo [ERROR] Backup failed during volume archiving.
    pause
    exit /b %errorlevel%
)

echo.
echo Backup successfully completed!
echo Saved to: backup\barangdb-backup.tar.gz
pause
