.PHONY: install dev test lint typecheck run docker-build docker-up

install:
	pip install -e ".[dev]"

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest

lint:
	ruff check app tests
	ruff format --check app tests

format:
	ruff check --fix app tests
	ruff format app tests

typecheck:
	mypy app

docker-build:
	docker build -t todo-api:local .

docker-up:
	docker compose up --build
