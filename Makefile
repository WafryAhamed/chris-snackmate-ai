.PHONY: help db-up db-down db-logs db-shell db-init backend-install backend-dev

help:
	@echo "SnackMate Development Commands"
	@echo "======================================"
	@echo ""
	@echo "Database Setup:"
	@echo "  make db-up        - Start PostgreSQL container"
	@echo "  make db-down      - Stop PostgreSQL container"
	@echo "  make db-logs      - View PostgreSQL logs"
	@echo "  make db-shell     - Access PostgreSQL CLI"
	@echo "  make db-init      - Initialize database schema"
	@echo ""
	@echo "Backend Development:"
	@echo "  make backend-install - Install Python dependencies"
	@echo "  make backend-dev     - Start FastAPI dev server (port 8000)"
	@echo ""
	@echo "Quick Start:"
	@echo "  1. make db-up"
	@echo "  2. make db-init"
	@echo "  3. make backend-install"
	@echo "  4. make backend-dev"

# Database targets
db-up:
	docker-compose up -d postgres
	@echo "PostgreSQL is starting... waiting for health check"
	@sleep 3
	@docker-compose ps

db-down:
	docker-compose down
	@echo "PostgreSQL stopped"

db-logs:
	docker-compose logs -f postgres

db-shell:
	docker exec -it snackmate_db psql -U snackmate_user -d snackmate

db-init:
	docker exec -i snackmate_db psql -U snackmate_user -d snackmate < database/schema.sql
	@echo "Database schema initialized"

# Backend targets
backend-install:
	cd backend && pip install -r requirements.txt
	@echo "Backend dependencies installed"

backend-dev:
	cd backend && uvicorn main:app --reload --port 8000
