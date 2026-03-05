# GCIP - Geopolitical Conflict Intelligence Platform

Production-minded, self-hosted platform for public-news geopolitical risk monitoring.

## Quickstart (one-command local dev)

```bash
cp .env.example .env
docker compose up --build
```

Then in another terminal:

```bash
make migrate
make seed
make doctor
```

- API: http://localhost:8000/docs
- UI: http://localhost:5173
- Health: http://localhost:8000/api/v1/health

## Free-tier deployment targets

- Frontend: Vercel
- Backend API: Render Web Service
- DB: Supabase Postgres
- Queue (optional): Upstash Redis

Start with `QUEUE_ENABLED=false` for simpler free-tier operation.

## Required environment variables

See `.env.example` and `docs/DEPLOY_FREE_TIERS.md`.

## Security notes

- Server-side RBAC checks on sensitive endpoints.
- API keys stored hashed.
- Prod startup fails on weak JWT or wildcard CORS.
- Request size limit + rate limiting middleware enabled in prod.
