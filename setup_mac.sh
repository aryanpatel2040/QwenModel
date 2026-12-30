#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${PROJECT_DIR}/.venv"

echo "==> Setting up local Qwen chatbot in: ${PROJECT_DIR}"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Error: python3 not found. Please install Python 3.10+ first." >&2
    exit 1
fi

echo "==> Using $(python3 --version)"

if [ ! -d "${VENV_DIR}" ]; then
    echo "==> Creating virtual environment at .venv ..."
    python3 -m venv "${VENV_DIR}"
else
    echo "==> Reusing existing virtual environment at .venv"
fi

# shellcheck disable=SC1091
source "${VENV_DIR}/bin/activate"

echo "==> Upgrading pip and installing requirements.txt ..."
python -m pip install --upgrade pip
python -m pip install -r "${PROJECT_DIR}/requirements.txt"

if [ ! -f "${PROJECT_DIR}/.env" ]; then
    cp "${PROJECT_DIR}/.env.example" "${PROJECT_DIR}/.env"
    echo "==> Created .env from .env.example"
else
    echo "==> Keeping existing .env"
fi

echo ""
echo "Python environment setup complete!"
if ! command -v ollama >/dev/null 2>&1; then
    echo "Note: Ollama is not installed yet."
    echo "Install it with: brew install ollama"
else
    echo "Ollama detected: $(command -v ollama)"
fi
echo ""
echo "Next steps (see README.md):"
echo "  1. Start Ollama:   ollama serve"
echo "  2. Download model: ollama pull qwen2.5:3b"
echo "  3. Start chatting: source .venv/bin/activate && python chat.py"
