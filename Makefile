.PHONY: dev install test clean init-db

dev:
	@echo "Starting development servers..."
	@./scripts/dev.sh

install:
	cd backend && pip install -e ".[dev]"
	cd frontend && npm install

init-db:
	cd backend && python -m app.init_db

test:
	cd backend && pytest tests/ -v
	cd e2e && npm test

test-backend:
	cd backend && pytest tests/ -v --cov=app

test-frontend:
	cd e2e && npm test

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name "node_modules" -exec rm -rf {} +
	find . -type d -name ".venv" -exec rm -rf {} +
	find . -type d -name "venv" -exec rm -rf {} +
