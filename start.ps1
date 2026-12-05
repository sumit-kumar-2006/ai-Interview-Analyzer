$ErrorActionPreference = "Stop"
Write-Host "Starting AI Interview Analyzer (Backend + Frontend)..." -ForegroundColor Cyan
Write-Host "App URL:   http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "Admin URL: http://127.0.0.1:8000/admin" -ForegroundColor Green
& "$PSScriptRoot\venv\Scripts\python.exe" "$PSScriptRoot\run.py"
