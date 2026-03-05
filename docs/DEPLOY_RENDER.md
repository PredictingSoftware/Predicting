# DEPLOY_RENDER

- Runtime: Python 3.12
- Build command: `pip install -e backend`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT --app-dir backend`
- Health check path: `/api/v1/health`

Set env vars (required):
`ENV, DATABASE_URL, JWT_SECRET, JWT_ACCESS_TTL_MIN, JWT_REFRESH_TTL_DAYS, CORS_ORIGINS, APP_BASE_URL, FIRST_ADMIN_EMAIL, FIRST_ADMIN_PASSWORD`.
