# Run automated functional tests (no running server required)
$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot\..

if (-not (Test-Path ".\venv\Scripts\python.exe")) {
    Write-Host "Virtual environment not found. Create it first:"
    Write-Host "  python -m venv venv"
    exit 1
}

.\venv\Scripts\python.exe -m pip install -r requirements-dev.txt | Out-Null
.\venv\Scripts\python.exe -m pytest tests/test_functional.py -v
