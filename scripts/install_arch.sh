#!/usr/bin/env bash
# Production setup for Arch Linux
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

PYTHON="${PYTHON:-python}"

echo "==> Installing Arch system packages"
if ! sudo pacman -S --needed --noconfirm \
    python \
    python-pip \
    pyside6 \
    python-psutil; then
    echo ""
    echo "Package install failed. If you see 'target not found', sync the DB once:"
    echo "  sudo pacman -Sy"
    echo "Then re-run: ./scripts/install_arch.sh"
    exit 1
fi

echo "==> Installing Ollama (optional)"
if ! sudo pacman -S --needed --noconfirm ollama; then
    echo "Warning: ollama not installed — install manually for AI features."
fi

create_venv "$PYTHON"
activate_venv

if ! python -m pip --version &>/dev/null; then
    echo "pip missing in venv — recreating"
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

echo "==> Enable Ollama (if installed)"
sudo systemctl enable --now ollama 2>/dev/null || true

VENV_DIR="$(resolve_venv_dir)"
echo ""
echo "Setup complete."
echo "  source ${VENV_DIR}/bin/activate"
echo "  python scripts/test_snapshot.py"
echo "  python -m archguard"
echo ""
echo "Or use: ./scripts/run_dev.sh"
