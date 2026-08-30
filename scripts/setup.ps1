# One-command setup for Windows (PowerShell).
# Usage: powershell -ExecutionPolicy Bypass -File scripts\setup.ps1

Set-Location (Join-Path $PSScriptRoot "..")

Write-Host "==> Creating virtual environment (.venv)"
python -m venv .venv

Write-Host "==> Installing Python dependencies"
.\.venv\Scripts\pip install --upgrade pip -q
.\.venv\Scripts\pip install -r requirements.txt -q

if (-Not (Test-Path .env)) {
    Write-Host "==> Creating .env from .env.example"
    Copy-Item .env.example .env
    Write-Host "    -> Edit .env and add your TAVILY_API_KEY before running the pipeline."
} else {
    Write-Host "==> .env already exists, leaving it as-is"
}

Write-Host ""
Write-Host "==> Checking for Ollama"
if (-Not (Get-Command ollama -ErrorAction SilentlyContinue)) {
    Write-Host "    Ollama is not installed. Install it from https://ollama.com/download"
    Write-Host "    then re-run this script."
    exit 1
}

Write-Host "==> Pulling llama3.1:8b (skips if already downloaded)"
ollama pull llama3.1:8b

Write-Host ""
Write-Host "Setup complete."
Write-Host "Next steps:"
Write-Host "  1. Make sure the Ollama app/service is running."
Write-Host "  2. Edit .env and add your TAVILY_API_KEY if you haven't yet."
Write-Host "  3. Run: .venv\Scripts\python -m src.main `"your topic here`""
