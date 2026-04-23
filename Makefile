.PHONY: help db-up db-down db-logs db-shell db-init backend-install backend-dev test-products seed embed pull-model ollama-check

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
	@echo "LLM Setup (Ollama - Local):"
	@echo "  make pull-model   - Download llama3 model for Ollama"
	@echo "  make ollama-check - Check available Ollama models"
	@echo ""
	@echo "Backend Development:"
	@echo "  make backend-install - Install Python dependencies"
	@echo "  make backend-dev     - Start FastAPI dev server (port 8000)"
	@echo "  make test-products   - Test products API endpoint"
	@echo "  make seed            - Seed database with 10 sample products"
	@echo "  make embed           - Generate embeddings for all products"
	@echo ""
	@echo "Quick Start:"
	@echo "  1. make db-up"
	@echo "  2. make db-init"
	@echo "  3. make backend-install"
	@echo "  4. make seed"
	@echo "  5. make embed"
	@echo "  6. make pull-model (optional, for local AI)"
	@echo "  7. make backend-dev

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

test-products:
	curl http://localhost:8000/api/products | python3 -m json.tool

seed:
	cd backend && python3 scripts/seed_products.py

embed:
	cd backend && python3 scripts/seed_embeddings.py

pull-model:
	ollama pull llama3
	@echo "✓ llama3 model downloaded"

ollama-check:
	curl http://localhost:11434/api/tags | python3 -m json.tool

admin-test:
	curl -H "X-Admin-Key: snackmate-admin-2024" http://localhost:8000/api/admin/products | python3 -m json.tool
