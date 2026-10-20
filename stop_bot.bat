@echo off
echo ========================================================
echo   Stopping Daily Kalvium Form Bot (Windows Scheduler)
echo ========================================================
schtasks /delete /tn "DailyKalviumWIFormBot" /f
echo.
if %ERRORLEVEL% equ 0 (
    echo [SUCCESS] Local daily scheduled task has been removed from your PC!
    echo The bot is now stopped and will no longer fill the form automatically.
) else (
    echo [INFO] Task was already removed or not found.
)
echo.
echo To restart the bot in the future, double-click 'setup_windows_scheduler.bat'.
echo ========================================================
pause
