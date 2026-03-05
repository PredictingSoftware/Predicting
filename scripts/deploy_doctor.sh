#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

fail(){ echo "[FAIL] $1"; exit 1; }
ok(){ echo "[OK] $1"; }

MODE="local"; [[ -n "${CI:-}" ]] && MODE="ci"; [[ "${ENV:-dev}" == "prod" ]] && MODE="prod"
echo "Deployment Doctor mode: $MODE"

required=(ENV DATABASE_URL JWT_SECRET JWT_ACCESS_TTL_MIN JWT_REFRESH_TTL_DAYS CORS_ORIGINS APP_BASE_URL FIRST_ADMIN_EMAIL FIRST_ADMIN_PASSWORD)
for v in "${required[@]}"; do [[ -n "${!v:-}" ]] || fail "Missing env var: $v"; done
ok "Required env vars present"

python3 - <<'PY' || fail "DATABASE_URL TCP connectivity failed"
import os, socket, urllib.parse
u=urllib.parse.urlparse(os.environ['DATABASE_URL'].replace('postgresql+psycopg','postgresql'))
host=u.hostname or 'localhost'; port=u.port or 5432
s=socket.socket(); s.settimeout(3); s.connect((host,port)); s.close()
print('tcp-ok',host,port)
PY
ok "Database host:port reachable"

if command -v alembic >/dev/null 2>&1; then
  (cd backend && DATABASE_URL="$DATABASE_URL" alembic current) >/tmp/alembic_current.txt || fail "Alembic current failed"
  cat /tmp/alembic_current.txt
  ok "Alembic status check passed"
else
  fail "alembic command not found. Install backend dependencies first (pip install -e backend)."
fi

if [[ "${QUEUE_ENABLED:-false}" == "true" ]]; then
  [[ -n "${REDIS_URL:-}" ]] || fail "QUEUE_ENABLED=true but REDIS_URL missing"
  python3 - <<'PY' || fail "Redis TCP check failed"
import os, socket, urllib.parse
u=urllib.parse.urlparse(os.environ['REDIS_URL'])
host=u.hostname or 'localhost'; port=u.port or 6379
s=socket.socket(); s.settimeout(3); s.connect((host,port)); s.close(); print('redis-tcp-ok')
PY
  ok "Redis reachable"
else
  echo "[INFO] Queue disabled; manual ingest/score endpoints stay available."
fi

[[ "${CORS_ORIGINS}" == *"http"* ]] || fail "CORS_ORIGINS must include one or more URLs"

echo "\nNext steps:"
echo "1) Vercel: deploy frontend/, set VITE_API_BASE_URL to Render API URL"
echo "2) Render API: build 'pip install -e backend', start 'uvicorn app.main:app --host 0.0.0.0 --port \$PORT --app-dir backend'"
echo "3) Supabase: set DATABASE_URL then run make migrate-prod DATABASE_URL=... && make seed-prod"
echo "4) Upstash optional: set QUEUE_ENABLED=true and REDIS_URL, deploy render.yaml worker service"
