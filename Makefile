.PHONY: dev install test migrate lint

install:
	pip install -r requirements.txt

dev:
	DEBUG=true python run.py

test:
	pytest tests/ -v --tb=short

migrate:
	alembic upgrade head

migration:
	alembic revision --autogenerate -m "$(name)"

lint:
	ruff check app/ --fix

docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f api
