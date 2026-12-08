@echo off
setlocal
cd /d "%~dp0"
".venv-trocr\Scripts\python.exe" scripts\train_trocr_decoder.py %*
exit /b %errorlevel%
