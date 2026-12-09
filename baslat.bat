@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -m app.database
set PORT=8081
start "" "http://localhost:8081"
python -m app.server
pause
