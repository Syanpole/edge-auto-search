@echo off
REM Quick run script for Auto Search

echo Microsoft Edge Auto Search
echo ==========================
echo.
echo Options:
echo   1. Open GUI (Recommended)
echo   2. Run Account 1 - Sean Paul (12 AM - 2 AM)
echo   3. Run Account 2 - Sean (3 AM - 5 AM)
echo   4. Start Scheduler (runs continuously)
echo   5. Exit
echo.

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo Opening GUI...
    python gui.py
)
if "%choice%"=="2" (
    echo Running Account 1 - Sean Paul...
    python auto_search.py --account 0
)
if "%choice%"=="3" (
    echo Running Account 2 - Sean...
    python auto_search.py --account 1
)
if "%choice%"=="4" (
    echo Starting Scheduler...
    python scheduler.py
)
if "%choice%"=="5" (
    exit
)

pause
