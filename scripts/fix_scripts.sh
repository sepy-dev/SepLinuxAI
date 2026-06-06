#!/bin/sh
# Fix Windows CRLF line endings on shell scripts (run once if you see "set: pipefail" errors)
cd "$(dirname "$0")" || exit 1
for f in *.sh; do
    [ -f "$f" ] || continue
    tr -d '\r' < "$f" > "$f.tmp" && mv "$f.tmp" "$f"
    chmod +x "$f"
done
echo "Fixed line endings in scripts/*.sh"
