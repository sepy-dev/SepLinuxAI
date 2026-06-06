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

PYTHON="${PYTHON:-python3}"
if ! command -v "$PYTHON" &>/dev/null; then
    PYTHON=python
fi

echo "==> Using: $($PYTHON --version)"

if ! "$PYTHON" -m pip --version &>/dev/null; then
    echo "ERROR: pip not found for $PYTHON"
    echo "On Arch run:  sudo pacman -S python-pip"
    echo "On Ubuntu:    sudo apt-get install python3-pip"
    exit 1
fi

create_venv "$PYTHON"
activate_venv

if ! python -m pip --version &>/dev/null; then
    echo "Recreating venv (pip was missing inside venv)"
    deactivate 2>/dev/null || true
    VENV_DIR="$(resolve_venv_dir)"
    rm -rf "$VENV_DIR"
    create_venv "$PYTHON"
    activate_venv
fi

echo "==> Installing Python packages"
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"

mkdir -p data

echo "==> Verifying imports"
python -c "import archguard; import PySide6; import psutil; import httpx; print('OK')"

VENV_DIR="$(resolve_venv_dir)"
echo ""
echo "Done. Activate: source ${VENV_DIR}/bin/activate"
echo "Test:         python scripts/test_snapshot.py"
echo "Run GUI:      python -m archguard"
