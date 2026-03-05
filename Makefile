SHELL := /bin/bash

export ENV ?= dev

.PHONY: dev test lint migrate seed doctor ingest-once score-now migrate-prod seed-prod

dev:
	docker compose up --build

test:
	cd backend && pytest -q
	cd frontend && npm test

lint:
	cd backend && ruff check app tests || true

migrate:
	./scripts/run_migrations.sh

migrate-prod:
	DATABASE_URL=$(DATABASE_URL) ./scripts/run_migrations.sh

seed:
	cd backend && python -m app.db.seed

seed-prod:
	cd backend && python -m app.db.seed

doctor:
	./scripts/deploy_doctor.sh

ingest-once:
	curl -X POST http://localhost:8000/api/v1/ingest/run

score-now:
	curl -X POST http://localhost:8000/api/v1/score/run
