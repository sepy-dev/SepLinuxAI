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

if [[ -f "$(resolve_venv_dir)/bin/activate" ]]; then
    activate_venv
fi

export PYTHONPATH="${ROOT}/src:${PYTHONPATH:-}"
python -m archguard "$@"
