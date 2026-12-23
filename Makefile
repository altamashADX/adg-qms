.PHONY: api web test up down
api:
	cd apps/api && uvicorn app.main:app --reload --port 8000
web:
	cd apps/web && npm run dev
test:
	cd apps/api && PYTHONPATH=. pytest -q
up:
	docker compose up --build
down:
	docker compose down
