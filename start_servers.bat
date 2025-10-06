@echo off
echo Starting Marketing Data Tools Servers
echo =====================================

echo.
echo Checking for existing processes...

REM Check if port 8000 is in use and kill processes
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :8000') do (
    echo Killing process %%a using port 8000...
    taskkill /PID %%a /F >nul 2>&1
)

REM Check if port 5173 is in use and kill processes  
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5173') do (
    echo Killing process %%a using port 5173...
    taskkill /PID %%a /F >nul 2>&1
)

echo.
echo Starting Backend Server (FastAPI + SQL AI Agent)...
start "Backend Server" cmd /k "cd apps\py-exec\app && python -m uvicorn main:app --host 0.0.0.0 --port 8000"

echo.
echo Waiting 5 seconds for backend to start...
timeout /t 5 /nobreak >nul

echo.
echo Starting Frontend Server (React + Vite)...
start "Frontend Server" cmd /k "cd frontend && pnpm dev"

echo.
echo =====================================
echo Servers are starting up!
echo.
echo Backend (API): http://localhost:8000
echo Frontend (UI): http://localhost:5173
echo.
echo SQL AI Agent Test: http://localhost:8000/reports/sql-ai-agent/test
echo Discovery Endpoint: http://localhost:8000/reports/sql-ai-agent/discover
echo.
echo Press any key to exit this window...
pause >nul
