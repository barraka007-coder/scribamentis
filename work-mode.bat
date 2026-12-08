@echo off
setlocal
cd /d "%~dp0"
".venv\Scripts\python.exe" -X utf8 -m scriba.operations WORK
exit /b %errorlevel%
