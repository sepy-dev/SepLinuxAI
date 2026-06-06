#!/usr/bin/env bash
_SCRIPTS="$(cd "$(dirname "$0")" && pwd)"
for _f in "$_SCRIPTS"/*.sh; do
    [ -f "$_f" ] && tr -d '\r' < "$_f" > "$_f.__lf" && mv "$_f.__lf" "$_f"
done
chmod +x "$_SCRIPTS"/*.sh 2>/dev/null || true

set -euo pipefail

ROOT="$(cd "$_SCRIPTS/.." && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source "$ROOT/scripts/common.sh"

echo "==> Installing system dependencies (no apt update)"
sudo apt-get install -y --no-install-recommends \
    python3.12 \
    python3.12-venv \
    python3-pip \
    libgl1 \
    libglib2.0-0 \
    libxcb-cursor0 \
    libxkbcommon-x11-0 \
    libegl1 \
    libdbus-1-3

create_venv python3.12
activate_venv

echo "==> Installing Python packages"
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"

echo "==> Initializing data directory"
mkdir -p data

echo "==> Verifying imports"
python -c "import archguard; import PySide6; import psutil; import httpx; print('OK')"

VENV_DIR="$(resolve_venv_dir)"
echo ""
echo "Setup complete. Activate with: source ${VENV_DIR}/bin/activate"
echo "Run snapshot test: python scripts/test_snapshot.py"
echo "Run GUI (needs DISPLAY): python -m archguard"
