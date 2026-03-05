Integration test procedure:
1. docker compose up -d
2. run seed
3. call POST /api/v1/ingest/run
4. assert /api/v1/ingest/status events > 0
