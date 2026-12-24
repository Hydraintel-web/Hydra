$ErrorActionPreference = "Stop"

$venvPython = Join-Path (Get-Location) ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) {
    throw "HYDRA virtual environment not found. Run .\scripts\setup-windows.ps1 first."
}

& $venvPython -m streamlit run app.py
