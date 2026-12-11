@echo off
rem Run File Automation Tool from a clone (Windows). No install needed.
rem Usage: run.bat demo ^| run.bat organize .\my_files [--execute]
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src;%PYTHONPATH%"
python -m file_automation %*
exit /b %ERRORLEVEL%
