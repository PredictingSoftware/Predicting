# DEPLOY_FREE_TIERS

## Architecture
- Vercel hosts `frontend/`
- Render hosts `backend`
- Supabase hosts Postgres
- Upstash Redis optional for queue

## Minimal mode (recommended first)
- `QUEUE_ENABLED=false`
- Use manual triggers `/api/v1/ingest/run` and `/api/v1/score/run`

## Checklist
1. Provision Supabase DB and copy connection string into `DATABASE_URL`.
2. Deploy backend on Render with env vars from `.env.example`.
3. Deploy frontend on Vercel with `VITE_API_BASE_URL` set to Render URL.
4. Run `scripts/deploy_doctor.sh` in Render shell.
