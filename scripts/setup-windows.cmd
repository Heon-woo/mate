@echo off
setlocal

where node >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Node.js 20 is required.
    exit /b 1
)

for /f "tokens=1 delims=." %%V in ('node -p "process.versions.node"') do set "NODE_MAJOR=%%V"
if not "%NODE_MAJOR%"=="20" (
    echo [ERROR] Node.js 20 is required. Current version:
    node --version
    exit /b 1
)

where corepack >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Corepack is required. Reinstall Node.js 20 with Corepack.
    exit /b 1
)

call corepack enable
call corepack prepare pnpm@10.33.4 --activate

cd /d "%~dp0..\frontend"
call pnpm install --frozen-lockfile
if %errorlevel% neq 0 (
    echo [ERROR] Frontend dependencies could not be installed.
    exit /b 1
)

cd /d "%~dp0..\backend"
where py >nul 2>nul
if %errorlevel% equ 0 (
    py -3.11 -m venv .venv 2>nul
    if not exist ".venv\Scripts\python.exe" py -3.10 -m venv .venv
) else (
    python -m venv .venv
)

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Python 3.10 or 3.11 virtual environment could not be created.
    exit /b 1
)

".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Backend dependencies could not be installed.
    exit /b 1
)

echo.
echo KPI Align setup completed.
echo Run scripts\start-windows.cmd to start the application.
pause
