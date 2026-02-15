.PHONY: help install lint format test eval run docker-build docker-up docker-down clean

help:
	@echo "GenAI Devkit - Available Commands"
	@echo "=================================="
	@echo "make install       - Install dependencies"
	@echo "make lint          - Run code linting (ruff)"
	@echo "make format        - Format code with ruff"
	@echo "make type-check    - Run type checking (mypy)"
	@echo "make test          - Run unit tests"
	@echo "make eval          - Run evaluation harness"
	@echo "make run           - Run API locally (uvicorn)"
	@echo "make docker-build  - Build Docker image"
	@echo "make docker-up     - Start Docker container"
	@echo "make docker-down   - Stop Docker container"
	@echo "make check-env     - Check environment configuration"
	@echo "make clean         - Clean up build artifacts"

install:
	pip install -e ".[dev]"

lint:
	ruff check apps/ libs/ evals/ scripts/ --fix

format:
	ruff format apps/ libs/ evals/ scripts/

type-check:
	mypy apps/api/app/ libs/llm/ --ignore-missing-imports

test:
	pytest apps/api/tests/ -v --cov=apps/api --cov=libs/llm

eval:
	python evals/run.py --dataset evals/datasets/smoke_chat.jsonl --log-level INFO

run:
	uvicorn apps.api.app.main:app --host 0.0.0.0 --port 8000 --reload

docker-build:
	docker build -f docker/Dockerfile -t genai-api:latest .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f api

check-env:
	python scripts/check_env.py

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .ruff_cache -exec rm -rf {} + 2>/dev/null || true
	find . -name .coverage -delete
	rm -rf build/ dist/ *.egg-info/
