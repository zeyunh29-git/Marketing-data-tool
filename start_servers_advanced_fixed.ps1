# Marketing Data Tools Advanced Server Startup Script
# This script handles port conflicts, process management, and server health checks

param(
    [switch]$Force,
    [switch]$SkipFrontend,
    [switch]$SkipBackend,
    [int]$BackendPort = 8000,
    [int]$FrontendPort = 5173
)

Write-Host "Marketing Data Tools Advanced Server Startup" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green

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
    param([int]$Port, [string]$ProcessName = "")
    try {
        $processes = Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess
        if ($processes) {
            foreach ($pid in $processes) {
                try {
                    $process = Get-Process -Id $pid -ErrorAction SilentlyContinue
                    if ($process) {
                        Write-Host "  Killing process: $($process.ProcessName) (PID: $pid) using port $Port" -ForegroundColor Yellow
                        Stop-Process -Id $pid -Force -ErrorAction SilentlyContinue
                        Start-Sleep -Milliseconds 500
                    }
                }
                catch {
                    Write-Host "  WARNING: Could not kill process $pid on port $Port" -ForegroundColor Yellow
                }
            }
        } else {
            Write-Host "  No processes found using port $Port" -ForegroundColor Green
        }
    }
    catch {
        Write-Host "  WARNING: Error checking processes on port $Port" -ForegroundColor Yellow
    }
}

# Function to wait for server to be ready
function Wait-ForServer {
    param([int]$Port, [string]$Name, [int]$TimeoutSeconds = 30)
    Write-Host "  Waiting for $Name to be ready on port $Port..." -ForegroundColor Yellow
    $elapsed = 0
    while ($elapsed -lt $TimeoutSeconds) {
        if (Test-Port -Port $Port) {
            Write-Host "  SUCCESS: $Name is ready on port $Port" -ForegroundColor Green
            return $true
        }
        Start-Sleep -Seconds 2
        $elapsed += 2
        Write-Host "  ." -NoNewline -ForegroundColor Yellow
    }
    Write-Host ""
    Write-Host "  WARNING: $Name did not start within $TimeoutSeconds seconds" -ForegroundColor Red
    return $false
}

# Function to test server health
function Test-ServerHealth {
    param([int]$Port, [string]$Name)
    try {
        $response = Invoke-RestMethod -Uri "http://localhost:$Port/health" -Method GET -TimeoutSec 5
        Write-Host "  SUCCESS: $Name health check passed" -ForegroundColor Green
        return $true
    }
    catch {
        Write-Host "  WARNING: $Name health check failed: $($_.Exception.Message)" -ForegroundColor Yellow
        return $false
    }
}

# Function to start backend server
function Start-BackendServer {
    Write-Host ""
    Write-Host "Backend Server Management" -ForegroundColor Cyan
    Write-Host "=========================" -ForegroundColor Cyan
    
    if (Test-Port -Port $BackendPort) {
        if ($Force) {
            Write-Host "WARNING: Backend server already running on port $BackendPort" -ForegroundColor Yellow
            Write-Host "Stopping existing backend processes..." -ForegroundColor Yellow
            Stop-ProcessOnPort -Port $BackendPort -ProcessName "python"
            Start-Sleep -Seconds 2
        } else {
            Write-Host "SUCCESS: Backend server already running on port $BackendPort" -ForegroundColor Green
            return $true
        }
    }
    
    Write-Host "Starting Backend Server (FastAPI + SQL AI Agent)..." -ForegroundColor Yellow
    Write-Host "  Command: cd apps\py-exec\app; python -m uvicorn main:app --host 0.0.0.0 --port $BackendPort" -ForegroundColor Gray
    
    try {
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd apps\py-exec\app; python -m uvicorn main:app --host 0.0.0.0 --port $BackendPort" -WindowStyle Normal
        Write-Host "  SUCCESS: Backend server process started" -ForegroundColor Green
    }
    catch {
        Write-Host "  ERROR: Failed to start backend server: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
    
    # Wait for backend to be ready
    $backendReady = Wait-ForServer -Port $BackendPort -Name "Backend Server" -TimeoutSeconds 30
    
    if ($backendReady) {
        # Test health endpoint
        Test-ServerHealth -Port $BackendPort -Name "Backend Server"
    }
    
    return $backendReady
}

# Function to start frontend server
function Start-FrontendServer {
    Write-Host ""
    Write-Host "Frontend Server Management" -ForegroundColor Cyan
    Write-Host "==========================" -ForegroundColor Cyan
    
    if (Test-Port -Port $FrontendPort) {
        if ($Force) {
            Write-Host "WARNING: Frontend server already running on port $FrontendPort" -ForegroundColor Yellow
            Write-Host "Stopping existing frontend processes..." -ForegroundColor Yellow
            Stop-ProcessOnPort -Port $FrontendPort -ProcessName "node"
            Start-Sleep -Seconds 2
        } else {
            Write-Host "SUCCESS: Frontend server already running on port $FrontendPort" -ForegroundColor Green
            return $true
        }
    }
    
    Write-Host "Starting Frontend Server (React + Vite)..." -ForegroundColor Yellow
    Write-Host "  Command: cd frontend; pnpm dev" -ForegroundColor Gray
    
    try {
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd frontend; pnpm dev" -WindowStyle Normal
        Write-Host "  SUCCESS: Frontend server process started" -ForegroundColor Green
    }
    catch {
        Write-Host "  ERROR: Failed to start frontend server: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
    
    # Wait for frontend to be ready
    $frontendReady = Wait-ForServer -Port $FrontendPort -Name "Frontend Server" -TimeoutSeconds 30
    
    return $frontendReady
}

# Main execution
Write-Host ""
Write-Host "Configuration:" -ForegroundColor Cyan
Write-Host "  Backend Port: $BackendPort" -ForegroundColor Gray
Write-Host "  Frontend Port: $FrontendPort" -ForegroundColor Gray
Write-Host "  Force Restart: $Force" -ForegroundColor Gray
Write-Host "  Skip Backend: $SkipBackend" -ForegroundColor Gray
Write-Host "  Skip Frontend: $SkipFrontend" -ForegroundColor Gray

$backendReady = $false
$frontendReady = $false

# Start backend server
if (-not $SkipBackend) {
    $backendReady = Start-BackendServer
} else {
    Write-Host ""
    Write-Host "Skipping backend server startup" -ForegroundColor Yellow
    $backendReady = Test-Port -Port $BackendPort
}

# Start frontend server
if (-not $SkipFrontend) {
    $frontendReady = Start-FrontendServer
} else {
    Write-Host ""
    Write-Host "Skipping frontend server startup" -ForegroundColor Yellow
    $frontendReady = Test-Port -Port $FrontendPort
}

# Final status report
Write-Host ""
Write-Host "=============================================" -ForegroundColor Green
Write-Host "Final Status Report" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green

if ($backendReady) {
    Write-Host "SUCCESS: Backend (API): http://localhost:$BackendPort" -ForegroundColor Green
    Write-Host "  - Health Check: http://localhost:$BackendPort/health" -ForegroundColor Gray
    Write-Host "  - API Docs: http://localhost:$BackendPort/docs" -ForegroundColor Gray
    Write-Host "  - SQL AI Test: http://localhost:$BackendPort/reports/sql-ai-agent/test" -ForegroundColor Gray
    Write-Host "  - Discovery: http://localhost:$BackendPort/reports/sql-ai-agent/discover" -ForegroundColor Gray
} else {
    Write-Host "ERROR: Backend (API): http://localhost:$BackendPort - NOT READY" -ForegroundColor Red
}

if ($frontendReady) {
    Write-Host "SUCCESS: Frontend (UI): http://localhost:$FrontendPort" -ForegroundColor Green
} else {
    Write-Host "ERROR: Frontend (UI): http://localhost:$FrontendPort - NOT READY" -ForegroundColor Red
}

Write-Host ""

if ($backendReady -and $frontendReady) {
    Write-Host "All servers are running successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "You can now:" -ForegroundColor Cyan
    Write-Host "  1. Open http://localhost:$FrontendPort in your browser" -ForegroundColor White
    Write-Host "  2. Test the API at http://localhost:$BackendPort/docs" -ForegroundColor White
    Write-Host "  3. Use the SQL AI Agent discovery pattern" -ForegroundColor White
} elseif ($backendReady -or $frontendReady) {
    Write-Host "WARNING: Some servers are running. Check the status above." -ForegroundColor Yellow
} else {
    Write-Host "ERROR: No servers are running. Please check the error messages above." -ForegroundColor Red
}

Write-Host ""
Write-Host "Press any key to exit..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
