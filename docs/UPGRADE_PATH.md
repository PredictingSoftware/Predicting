# UPGRADE_PATH

- Render free -> paid: no code changes, same env vars/start command.
- Supabase free -> paid: no code changes, update plan only.
- Upstash free -> paid: no code changes, same `REDIS_URL`.
- VPS migration later: use `docker-compose.prod.yml` and reverse proxy (Nginx) in front.
