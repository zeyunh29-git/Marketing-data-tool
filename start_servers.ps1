# Marketing Data Tools Server Startup Script
Write-Host "Starting Marketing Data Tools Servers" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Green

# Function to check if a port is in use
function Test-Port {
    param([int]$Port)
    try {
        $connection = New-Object System.Net.Sockets.TcpClient
        $connection.Connect("localhost", $Port)
        $connection.Close()
        return $true
    }
    catch {
        return $false
    }
}

# Function to kill processes using a specific port
function Stop-ProcessOnPort {
    param([int]$Port)
    try {
        $processes = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess
        if ($processes) {
            foreach ($pid in $processes) {
                try {
                    Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
                    Write-Host "✓ Killed process $pid using port $Port" -ForegroundColor Green
                }
                catch {
                    Write-Host "⚠ Could not kill process $pid on port $Port" -ForegroundColor Yellow
                }
            }
        }
    }
    catch {
        Write-Host "⚠ No processes found using port $Port" -ForegroundColor Yellow
    }
}

# Function to wait for server to be ready
function Wait-ForServer {
    param([int]$Port, [string]$Name, [int]$TimeoutSeconds = 30)
    Write-Host "Waiting for $Name to be ready on port $Port..." -ForegroundColor Yellow
    $elapsed = 0
    while ($elapsed -lt $TimeoutSeconds) {
        if (Test-Port -Port $Port) {
            Write-Host "✓ $Name is ready on port $Port" -ForegroundColor Green
            return $true
        }
        Start-Sleep -Seconds 2
        $elapsed += 2
    }
    Write-Host "⚠ $Name did not start within $TimeoutSeconds seconds" -ForegroundColor Red
    return $false
}

Write-Host ""
Write-Host "Checking for existing processes..." -ForegroundColor Yellow

# Check and restart backend server (port 8000)
if (Test-Port -Port 8000) {
    Write-Host "⚠ Backend server already running on port 8000" -ForegroundColor Yellow
    Write-Host "Stopping existing backend processes..." -ForegroundColor Yellow
    Stop-ProcessOnPort -Port 8000
    Start-Sleep -Seconds 2
}

Write-Host ""
Write-Host "Starting Backend Server (FastAPI + SQL AI Agent)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd apps\py-exec\app; python -m uvicorn main:app --host 0.0.0.0 --port 8000"

# Wait for backend to be ready
Wait-ForServer -Port 8000 -Name "Backend Server" -TimeoutSeconds 30

# Check and restart frontend server (port 5173)
if (Test-Port -Port 5173) {
    Write-Host "⚠ Frontend server already running on port 5173" -ForegroundColor Yellow
    Write-Host "Stopping existing frontend processes..." -ForegroundColor Yellow
    Stop-ProcessOnPort -Port 5173
    Start-Sleep -Seconds 2
}

Write-Host ""
Write-Host "Starting Frontend Server (React + Vite)..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; pnpm dev"

# Wait for frontend to be ready
Wait-ForServer -Port 5173 -Name "Frontend Server" -TimeoutSeconds 30

Write-Host ""
Write-Host "=====================================" -ForegroundColor Green
Write-Host "Servers are starting up!" -ForegroundColor Green
Write-Host ""

# Final status check
$backendReady = Test-Port -Port 8000
$frontendReady = Test-Port -Port 5173

if ($backendReady) {
    Write-Host "✓ Backend (API): http://localhost:8000" -ForegroundColor Green
} else {
    Write-Host "✗ Backend (API): http://localhost:8000 - NOT READY" -ForegroundColor Red
}

if ($frontendReady) {
    Write-Host "✓ Frontend (UI): http://localhost:5173" -ForegroundColor Green
} else {
    Write-Host "✗ Frontend (UI): http://localhost:5173 - NOT READY" -ForegroundColor Red
}

Write-Host ""
Write-Host "SQL AI Agent Test: http://localhost:8000/reports/sql-ai-agent/test" -ForegroundColor Cyan
Write-Host "Discovery Endpoint: http://localhost:8000/reports/sql-ai-agent/discover" -ForegroundColor Cyan
Write-Host ""

if ($backendReady -and $frontendReady) {
    Write-Host "🎉 All servers are running successfully!" -ForegroundColor Green
} else {
    Write-Host "⚠ Some servers may not be ready. Check the logs above." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Press any key to exit..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
