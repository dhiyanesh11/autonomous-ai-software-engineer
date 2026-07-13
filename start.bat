@echo off
echo Starting Autonomous AI Software Engineer...
echo.

:: Kill anything on ports 8000 and 5173
for /f "tokens=5" %%a in ('netstat -aon ^| find ":8000 "') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| find ":5173 "') do taskkill /f /pid %%a >nul 2>&1

echo [1/2] Starting Backend API (FastAPI)...
start "Backend - FastAPI" cmd /k "cd /d "%~dp0backend" && uvicorn main:app --reload --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak > nul

echo [2/2] Starting Frontend Dashboard (Vite)...
start "Frontend - Vite" cmd /k "cd /d "%~dp0frontend" && npx vite --host 127.0.0.1 --port 5173"

echo.
echo Both servers started!
echo   Backend:  http://127.0.0.1:8000
echo   Frontend: http://127.0.0.1:5173
echo.
timeout /t 2 /nobreak > nul
start http://127.0.0.1:5173
