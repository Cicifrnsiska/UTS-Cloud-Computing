@echo off
echo ===================================================
echo  Restoring PostgreSQL Volume (db-data)
echo ===================================================
cd /d "%~dp0.."

if not exist backup\barangdb-backup.tar.gz (
    echo [ERROR] Backup archive 'backup\barangdb-backup.tar.gz' was not found.
    echo Please ensure the file is present in the backup folder before restoring.
    pause
    exit /b 1
)

echo Checking if database container (kompos-db) exists and is running...
docker ps -q -f name=kompos-db > temp_id.txt
set /p CONTAINER_ID=<temp_id.txt
del temp_id.txt

if "%CONTAINER_ID%"=="" (
    echo [ERROR] The database container 'kompos-db' is not running.
    echo Please run scripts\start.bat before attempting to restore.
    pause
    exit /b 1
)

echo Restoring volume files from backup archive...
docker run --rm --volumes-from kompos-db -v "%cd%\backup:/backup_src" alpine sh -c "rm -rf /var/lib/postgresql/data/* && tar -xzf /backup_src/barangdb-backup.tar.gz -C /var/lib/postgresql/data"

if %errorlevel% neq 0 (
    echo [ERROR] Restore failed.
    pause
    exit /b %errorlevel%
)

echo.
echo Database restored successfully! Restarting db service to reload configuration...
docker compose restart db

if %errorlevel% neq 0 (
    echo [WARNING] Failed to restart database service automatically. Please do it manually.
) else (
    echo Database restarted successfully and ready.
)

pause
