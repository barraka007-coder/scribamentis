@echo off
setlocal
cd /d "%~dp0"
".venv\Scripts\python.exe" -X utf8 scripts\register_codex.py %*
exit /b %errorlevel%
