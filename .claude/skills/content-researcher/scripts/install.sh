#!/usr/bin/env bash
# Install or upgrade content-researcher for Claude Code (and the .agents lane for Codex/other harnesses).
#
#   scripts/install.sh                 # personal install: ~/.claude/skills/content-researcher
#   scripts/install.sh --project DIR   # project install: DIR/.claude/skills/content-researcher
#
# Upgrades keep the target's .env, config/profile.md and config/sources.md.
# After installing, open Claude Code and run: /content-researcher setup
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE="$HOME"
if [[ "${1:-}" == "--project" ]]; then
  [[ -n "${2:-}" ]] || { echo "usage: $0 --project DIR" >&2; exit 2; }
  BASE="$(cd "$2" && pwd)"
elif [[ -n "${1:-}" ]]; then
  echo "usage: $0 [--project DIR]" >&2; exit 2
fi
DEST="$BASE/.claude/skills/content-researcher"

command -v python3 >/dev/null || { echo "python3 not found (need 3.12+)" >&2; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)' \
  || echo "WARNING: python3 is older than 3.12; install 3.12+ (or uv) before running research." >&2

if [[ "$SRC" != "$DEST" ]]; then
  mkdir -p "$DEST"
  # Copy everything except per-user state and caches; never overwrite the target's keys or config.
  tar -C "$SRC" \
      --exclude='./.env' --exclude='./config/profile.md' --exclude='./config/sources.md' \
      --exclude='./runs' --exclude='./dist' --exclude='./last-run.json' --exclude='./last-report.json' --exclude='__pycache__' --exclude='*.pyc' \
      -cf - . | tar -C "$DEST" -xf -
  echo "installed files to $DEST"
else
  echo "already running from $DEST; nothing to copy"
fi

# .agents lane for Codex and other Agent Skills harnesses: relative symlink, so the copies cannot drift.
mkdir -p "$BASE/.agents/skills"
if [[ ! -e "$BASE/.agents/skills/content-researcher" ]]; then
  ln -s "../../.claude/skills/content-researcher" "$BASE/.agents/skills/content-researcher"
  echo "linked $BASE/.agents/skills/content-researcher"
fi

chmod +x "$DEST"/scripts/*.py "$DEST"/scripts/*.sh 2>/dev/null || true
python3 "$DEST/scripts/setup.py" init >/dev/null
python3 "$DEST/scripts/setup.py" status
for b in yt-dlp node; do command -v "$b" >/dev/null || echo "optional: install $b (yt-dlp = YouTube, node = free X search)"; done
echo "next: open Claude Code and run /content-researcher setup"
