@echo off
setlocal

set "BACKEND=%~dp0..\backend"
set "FRONTEND=%~dp0..\frontend"

if not exist "%BACKEND%\.venv\Scripts\python.exe" (
    echo [ERROR] Backend environment is not installed.
    echo Run scripts\setup-windows.cmd first.
    pause
    exit /b 1
)

if not exist "%FRONTEND%\node_modules" (
    echo [ERROR] Frontend dependencies are not installed.
    echo Run scripts\setup-windows.cmd first.
    pause
    exit /b 1
)

start "KPI Align Backend" "%~dp0run-backend-windows.cmd"
start "KPI Align Frontend" "%~dp0run-frontend-windows.cmd"

echo KPI Align is starting.
echo Frontend: http://localhost:5173
echo API docs: http://localhost:8000/docs
echo.
echo Keep both server windows open while using the application.
timeout /t 3 >nul
start "" "http://localhost:5173"
