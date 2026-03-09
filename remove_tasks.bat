@echo off
REM Remove Windows Task Scheduler tasks for Auto Search
REM Run this script as Administrator

echo Removing Auto Search tasks from Windows Task Scheduler...
echo.

schtasks /delete /tn "AutoSearch_Account1_SeanPaul" /f
schtasks /delete /tn "AutoSearch_Account2_Sean" /f

echo.
echo Tasks removed successfully!
echo.
pause
