# TROUBLESHOOTING

- CORS issues: ensure frontend URL is included in `CORS_ORIGINS`.
- Cold starts on Render free: first request may be slow; health endpoint should still recover.
- Migration failures: verify `DATABASE_URL` and run `alembic current`.
- Queue issues: set `QUEUE_ENABLED=false` and use manual API triggers.
