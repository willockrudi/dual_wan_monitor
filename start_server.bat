@echo off
cd /d "%~dp0"
start "" python -m uvicorn app.main:app --reload
timeout /t 3 >nul
start "" http://127.0.0.1:8000
