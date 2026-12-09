#!/usr/bin/env bash
# Build a shareable archive of content-researcher with no keys, no personal config and no run output.
#   scripts/package.sh            -> dist/content-researcher-<date>.tar.gz
# Teammates: tar -xzf the archive, then run content-researcher/scripts/install.sh
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$SRC/dist/content-researcher-$(date +%Y-%m-%d).tar.gz"
mkdir -p "$SRC/dist"
tar -C "$(dirname "$SRC")" \
    --exclude='content-researcher/.env' \
    --exclude='content-researcher/config/profile.md' --exclude='content-researcher/config/sources.md' \
    --exclude='content-researcher/runs' --exclude='content-researcher/dist' \
    --exclude='content-researcher/last-run.json' --exclude='content-researcher/last-report.json' \
    --exclude='__pycache__' --exclude='*.pyc' \
    -czf "$OUT" "$(basename "$SRC")"
# Guard: refuse to ship anything that looks like a filled-in key.
if tar -xzOf "$OUT" --wildcards '*/.env' 2>/dev/null | grep -q .; then
  rm -f "$OUT"; echo "ERROR: .env ended up in the archive; aborted" >&2; exit 1
fi
echo "$OUT"
