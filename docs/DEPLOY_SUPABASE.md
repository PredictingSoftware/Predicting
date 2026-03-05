# DEPLOY_SUPABASE

1. Create a Supabase project.
2. Copy Postgres URL to `DATABASE_URL`.
3. Run migrations:
   `make migrate-prod DATABASE_URL='postgresql+psycopg://...'`
4. Seed idempotently:
   `make seed-prod`
