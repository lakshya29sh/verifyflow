#!/usr/bin/env bash
# One-command setup for macOS/Linux.
# Usage: bash scripts/setup.sh
set -e

cd "$(dirname "$0")/.."

echo "==> Creating virtual environment (.venv)"
python3 -m venv .venv

echo "==> Installing Python dependencies"
.venv/bin/pip install --upgrade pip -q
.venv/bin/pip install -r requirements.txt -q

if [ ! -f .env ]; then
    echo "==> Creating .env from .env.example"
    cp .env.example .env
    echo "    -> Edit .env and add your TAVILY_API_KEY before running the pipeline."
else
    echo "==> .env already exists, leaving it as-is"
fi

echo
echo "==> Checking for Ollama"
if ! command -v ollama &> /dev/null; then
    echo "    Ollama is not installed. Install it from https://ollama.com/download"
    echo "    then re-run this script."
    exit 1
fi

echo "==> Pulling llama3.1:8b (skips if already downloaded)"
ollama pull llama3.1:8b

echo
echo "Setup complete."
echo "Next steps:"
echo "  1. Make sure 'ollama serve' is running (it usually auto-starts)."
echo "  2. Edit .env and add your TAVILY_API_KEY if you haven't yet."
echo "  3. Run: .venv/bin/python -m src.main \"your topic here\""
