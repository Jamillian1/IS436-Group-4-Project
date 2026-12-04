@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (python server.py 5000) else (py -3 server.py 5000)
pause
