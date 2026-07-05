# ---------------------------------------------------------------------------
# run.ps1 - starts the Weather Monitoring Service stack on Windows:
#   1. FastAPI app (uvicorn)
#   2. Celery worker (--pool=solo, required on Windows)
#   3. Celery beat (scheduler)
#
# Redis is NOT started by this script. Redis runs inside WSL (Ubuntu) -
# start it manually in a WSL terminal before running this script:
#   sudo service redis-server start
#
# Usage:
#   .\run.ps1
#
# Press Ctrl+C to stop all three processes.
# ---------------------------------------------------------------------------

$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectDir

Write-Host "=== Weather Monitoring Service: startup ===" -ForegroundColor Cyan

# ---------------------------------------------------------------------------
# 1. Activate virtual environment
# ---------------------------------------------------------------------------
$activateScript = Join-Path $ProjectDir "venv\Scripts\Activate.ps1"
if (Test-Path $activateScript) {
    Write-Host "Activating virtual environment..."
    & $activateScript
} else {
    Write-Host "ERROR: venv\Scripts\Activate.ps1 not found. Create a venv first:" -ForegroundColor Red
    Write-Host "  python -m venv venv"
    Write-Host "  venv\Scripts\Activate.ps1"
    Write-Host "  pip install -r requirements.txt"
    exit 1
}

# ---------------------------------------------------------------------------
# 2. Check Redis (running inside WSL Ubuntu) is reachable on localhost:6379
#    Does not start Redis - start it manually inside your WSL terminal first:
#      sudo service redis-server start
# ---------------------------------------------------------------------------
Write-Host "Checking Redis (expected inside WSL, forwarded to localhost:6379)..."
$redisCheck = Test-NetConnection -ComputerName "localhost" -Port 6379 -WarningAction SilentlyContinue
if ($redisCheck.TcpTestSucceeded) {
    Write-Host "Redis is reachable on localhost:6379." -ForegroundColor Green
} else {
    Write-Host "WARNING: Could not reach Redis on localhost:6379." -ForegroundColor Yellow
    Write-Host "Start it inside your WSL Ubuntu terminal first:"
    Write-Host "  sudo service redis-server start"
    Write-Host "Continuing anyway - FastAPI/Celery will fail to connect if Redis isn't actually up."
}

# ---------------------------------------------------------------------------
# 3. Start FastAPI, Celery worker, and Celery beat as background jobs
# ---------------------------------------------------------------------------
New-Item -ItemType Directory -Force -Path "logs" | Out-Null

Write-Host "Starting FastAPI (uvicorn)..."
$fastapiJob = Start-Job -ScriptBlock {
    Set-Location $using:ProjectDir
    & "$using:ProjectDir\venv\Scripts\Activate.ps1"
    uvicorn app.main:app --reload *> "$using:ProjectDir\logs\fastapi.log"
}

Write-Host "Starting Celery worker (--pool=solo)..."
$workerJob = Start-Job -ScriptBlock {
    Set-Location $using:ProjectDir
    & "$using:ProjectDir\venv\Scripts\Activate.ps1"
    celery -A app.tasks.celery_app worker --loglevel=info --pool=solo *> "$using:ProjectDir\logs\celery_worker.log"
}

Write-Host "Starting Celery beat (scheduler)..."
$beatJob = Start-Job -ScriptBlock {
    Set-Location $using:ProjectDir
    & "$using:ProjectDir\venv\Scripts\Activate.ps1"
    celery -A app.tasks.celery_app beat --loglevel=info *> "$using:ProjectDir\logs\celery_beat.log"
}

Write-Host ""
Write-Host "=== All processes started ===" -ForegroundColor Cyan
Write-Host "FastAPI       (Job Id $($fastapiJob.Id)) -> http://127.0.0.1:8000/docs"
Write-Host "  log: logs\fastapi.log"
Write-Host "Celery worker (Job Id $($workerJob.Id))"
Write-Host "  log: logs\celery_worker.log"
Write-Host "Celery beat   (Job Id $($beatJob.Id))"
Write-Host "  log: logs\celery_beat.log"
Write-Host ""
Write-Host "Press Ctrl+C to stop all three." -ForegroundColor Cyan

# ---------------------------------------------------------------------------
# 4. Keep the script alive and clean up jobs on Ctrl+C
# ---------------------------------------------------------------------------
try {
    while ($true) {
        Start-Sleep -Seconds 2
    }
} finally {
    Write-Host ""
    Write-Host "Stopping FastAPI, Celery worker, and Celery beat..."
    Stop-Job $fastapiJob, $workerJob, $beatJob -ErrorAction SilentlyContinue
    Remove-Job $fastapiJob, $workerJob, $beatJob -Force -ErrorAction SilentlyContinue
    Write-Host "All processes stopped."
}