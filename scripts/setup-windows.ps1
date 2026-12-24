$ErrorActionPreference = "Stop"

Write-Host "HYDRA Sentinel setup - Windows 11" -ForegroundColor Yellow

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    throw "Python 3.11+ is required. Install it from https://www.python.org/downloads/windows/ and reopen PowerShell."
}

$pythonVersion = & python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
$parts = $pythonVersion.Split(".")
if ([int]$parts[0] -lt 3 -or ([int]$parts[0] -eq 3 -and [int]$parts[1] -lt 11)) {
    throw "Python 3.11 or newer is required. Detected $pythonVersion."
}

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    & python -m venv .venv
}

$venvPython = Join-Path (Get-Location) ".venv\Scripts\python.exe"
& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -e ".[dev]"

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example. Review the public RPC and token addresses; do not add private keys." -ForegroundColor Cyan
}

Write-Host "Setup complete. Start HYDRA with .\scripts\run-windows.ps1" -ForegroundColor Green
