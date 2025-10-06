@echo off
echo Starting Llama Server for SQL Agent
echo ====================================

REM Set environment variables
set LLM_PROVIDER=ollama
set OLLAMA_BASE_URL=http://localhost:8000
set OLLAMA_MODEL=llama2

REM Check if llama-cpp-python is available
python -c "import llama_cpp" 2>nul
if errorlevel 1 (
    echo Error: llama-cpp-python not installed
    echo Please install it first: pip install llama-cpp-python
    pause
    exit /b 1
)

REM Start the server
echo Starting server on http://localhost:8000
echo Press Ctrl+C to stop
echo.

python start_llama_server.py

pause
