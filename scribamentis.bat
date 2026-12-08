@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Nejprve spustte install.bat
  exit /b 1
)
".venv\Scripts\python.exe" -X utf8 -m scriba.cli %*
exit /b %errorlevel%
