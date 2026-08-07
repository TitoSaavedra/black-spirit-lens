if (-not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Host "Error: venv no encontrado" -ForegroundColor Red
    exit 1
}

& .\venv\Scripts\Activate.ps1
python sidecar/main.py
