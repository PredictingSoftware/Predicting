#!/usr/bin/env bash
set -euo pipefail
: "${DATABASE_URL:?DATABASE_URL is required}"
OUT_FILE="${1:-backup_$(date +%Y%m%d_%H%M%S).sql}"
pg_dump "$DATABASE_URL" > "$OUT_FILE"
echo "Backup written to $OUT_FILE"
