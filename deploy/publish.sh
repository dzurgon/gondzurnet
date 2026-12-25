#!/usr/bin/env bash
# Build the Zola site and publish it at ben.gondzur.net (served by Caddy from ~/docker/caddy/sites/ben)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${DEST:-$HOME/docker/caddy/sites/ben}"
ZOLA="${ZOLA:-zola}"

cd "$ROOT"
"$ZOLA" build
mkdir -p "$DEST"
# apod.json is written hourly by deploy/apod.py (cron), not by the build: keep it
rsync -a --delete-after --exclude=/apod.json "$ROOT/public/" "$DEST/"
echo "[ben.gondzur.net] published $ROOT/public -> $DEST"
