# Run live functional tests against a running server
$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot\..

if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    Write-Host "Virtual environment not found. Create it first:"
    Write-Host "  python -m venv venv"
    exit 1
}

$baseUrl = if ($env:BASE_URL) { $env:BASE_URL } else { "http://localhost:8000" }
Write-Host "Using BASE_URL=$baseUrl"
.\venv\Scripts\python.exe tests/run_live_functional_tests.py
