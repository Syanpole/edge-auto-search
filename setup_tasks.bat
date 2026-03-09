@echo off
REM Setup Windows Task Scheduler for Auto Search
REM Run this script as Administrator

echo Setting up Windows Task Scheduler for Auto Search...
echo.

REM Get current directory and Python path
set SCRIPT_DIR=%~dp0

REM Get full Python path automatically
for /f "delims=" %%i in ('where pythonw') do set PYTHONW_PATH=%%i
if "%PYTHONW_PATH%"=="" (
    for /f "delims=" %%i in ('where python') do set PYTHONW_PATH=%%i
)

echo Using Python: %PYTHONW_PATH%
echo Script dir: %SCRIPT_DIR%
echo.

REM Create task for Account 1 - Sean Paul (12:00 AM)
echo Creating task for Account 1 - Sean Paul (12:00 AM)...
schtasks /create /tn "AutoSearch_Account1_SeanPaul" /tr "\"%PYTHONW_PATH%\" \"%SCRIPT_DIR%auto_search.py\" --account 0" /sc daily /st 00:00 /f /rl HIGHEST

REM Create task for Account 2 - Sean (3:00 AM)
echo Creating task for Account 2 - Sean (3:00 AM)...
schtasks /create /tn "AutoSearch_Account2_Sean" /tr "\"%PYTHONW_PATH%\" \"%SCRIPT_DIR%auto_search.py\" --account 1" /sc daily /st 03:00 /f /rl HIGHEST

echo.
echo Task Scheduler setup complete!
echo.
echo Tasks created:
echo   - AutoSearch_Account1_SeanPaul  (runs at 12:00 AM daily)
echo   - AutoSearch_Account2_Sean      (runs at 3:00 AM daily)
echo.
echo To view/manage tasks:
echo   1. Press Win + R, type: taskschd.msc, press Enter
echo   2. Look under "Task Scheduler Library"
echo.
echo To remove tasks: Run remove_tasks.bat as Administrator
echo.
pause
