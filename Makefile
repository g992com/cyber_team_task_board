.PHONY: dev init-db backend frontend test test-backend install

dev:
	@echo "Starting development environment..."
  ifdef SystemRoot
		powershell -ExecutionPolicy Bypass -File scripts/dev.ps1
  else
		bash scripts/dev.sh
  endif

init-db:
	cd backend && python scripts/init_db.py

backend:
	cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend:
	cd frontend && npm run dev

install:
	cd backend && pip install -r requirements.txt
	cd frontend && npm install

test: test-backend

test-backend:
	cd backend && python -m pytest app/tests/ -v
