@echo off
setlocal
cd /d "%~dp0"
".venv\Scripts\python.exe" -X utf8 -m pytest -q
if errorlevel 1 exit /b %errorlevel%
".venv\Scripts\python.exe" -X utf8 scripts\smoke_mcp.py
if errorlevel 1 exit /b %errorlevel%
".venv\Scripts\python.exe" -X utf8 -m scriba.cli status
exit /b %errorlevel%
