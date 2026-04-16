@echo off
chcp 65001 >nul
echo =============================================
echo   OpsData News Aggregator v2.1
echo   25 Financial News Sources + AI Review
echo =============================================
echo.

echo [1/3] Starting backend (port 8000)...
cd /d "%~dp0backend"
start "NewsAPI-Backend" cmd /c "python main.py"

echo [2/3] Installing frontend dependencies...
cd /d "%~dp0frontend"
call npm install --silent 2>nul

echo [3/3] Starting frontend (port 3000)...
echo.
echo   Frontend:  http://localhost:3000
echo   Backend:   http://localhost:8000
echo.
echo   Press Ctrl+C to stop
echo =============================================

npx vite --port 3000 --host
