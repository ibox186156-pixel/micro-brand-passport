.PHONY: install dev test lint typecheck quality docker-build docker-run

install:
	python3 -m venv .venv
	.venv/bin/python -m pip install -e ".[dev]"

dev:
	.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

test:
	.venv/bin/python -m pytest

lint:
	.venv/bin/ruff check .

typecheck:
	.venv/bin/mypy app

quality: lint typecheck test

docker-build:
	docker build -t micro-brand-passport .

docker-run:
	docker run --rm -p 8000:8000 --env-file .env micro-brand-passport
