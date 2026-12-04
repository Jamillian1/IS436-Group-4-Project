@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (python clientgui.py 5000) else (py -3 clientgui.py 5000)
pause
