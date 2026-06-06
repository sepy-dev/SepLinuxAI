#!/usr/bin/env bash
_SCRIPTS="$(cd "$(dirname "$0")" && pwd)"
for _f in "$_SCRIPTS"/*.sh; do
    [ -f "$_f" ] && tr -d '\r' < "$_f" > "$_f.__lf" && mv "$_f.__lf" "$_f"
done
chmod +x "$_SCRIPTS"/*.sh 2>/dev/null || true

set -euo pipefail

MODEL="${1:-llama3.2}"

if ! command -v ollama &>/dev/null; then
    echo "Ollama not installed. Install it first."
    exit 1
fi

echo "==> Pulling model: $MODEL"
ollama pull "$MODEL"

echo "==> Available models:"
ollama list
