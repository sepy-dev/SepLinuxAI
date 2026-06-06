#!/usr/bin/env bash
# Shared helpers for install scripts
set -euo pipefail

# Resolve project root (caller must not cd away before sourcing)
_script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$_script_dir/.." && pwd)"

is_hgfs_path() {
    local path="$1"
    [[ "$path" == /mnt/hgfs/* ]] || [[ "$path" == /mnt/hgfs ]]
}

default_venv_dir() {
    if is_hgfs_path "$PROJECT_ROOT"; then
        echo "${HOME}/.local/venvs/archguard-dproj"
    else
        echo "${PROJECT_ROOT}/.venv"
    fi
}

resolve_venv_dir() {
    if [[ -n "${VENV_DIR:-}" ]]; then
        echo "$VENV_DIR"
    elif [[ -f "${PROJECT_ROOT}/.venv-location" ]]; then
        tr -d '\r' < "${PROJECT_ROOT}/.venv-location"
    else
        default_venv_dir
    fi
}

create_venv() {
    local python="${1:-python}"
    local venv_dir
    venv_dir="$(resolve_venv_dir)"

    if [[ -f "${venv_dir}/bin/activate" ]]; then
        echo "==> Using existing venv: ${venv_dir}"
        echo "${venv_dir}" > "${PROJECT_ROOT}/.venv-location"
        return 0
    fi

    echo "==> Creating virtual environment: ${venv_dir}"
    if is_hgfs_path "$PROJECT_ROOT"; then
        echo "    (VMware HGFS detected — venv placed outside shared folder)"
    fi

    mkdir -p "$(dirname "$venv_dir")"
    rm -rf "$venv_dir"

    # --copies: required on HGFS and other filesystems without symlink support
    if ! "$python" -m venv --copies "$venv_dir"; then
        echo "ERROR: Failed to create venv at ${venv_dir}"
        exit 1
    fi

    echo "${venv_dir}" > "${PROJECT_ROOT}/.venv-location"
}

activate_venv() {
    local venv_dir
    venv_dir="$(resolve_venv_dir)"
    if [[ ! -f "${venv_dir}/bin/activate" ]]; then
        echo "ERROR: venv not found at ${venv_dir}"
        echo "Run: ./scripts/install_arch.sh"
        exit 1
    fi
    # shellcheck disable=SC1091
    source "${venv_dir}/bin/activate"
}
