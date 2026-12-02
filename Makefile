up:
	docker compose up -d
down:
	docker compose down -v
logs:
	docker compose logs -f --tail=100
test:
	pytest tests/ -v --cov=. --cov-report=term-missing
lint:
	ruff check .
venv:
	python -m venv .venv
	.venv\Scripts\activate && pip install -e ".[dev]"
