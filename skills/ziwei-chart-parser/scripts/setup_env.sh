#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORKSPACE="$(cd "$ROOT/../.." && pwd)"
VENV="$WORKSPACE/.venvs/ziwei-chart-parser"
mkdir -p "$WORKSPACE/.venvs"

python3 -m venv "$VENV"
source "$VENV/bin/activate"
pip install -q --upgrade pip
pip install -q rapidocr_onnxruntime pillow numpy

echo "Ready: $VENV"
echo "Activate with: source $VENV/bin/activate"
