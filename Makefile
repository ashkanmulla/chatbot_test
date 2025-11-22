# CEO Analytics Chatbot - Makefile
# Quick commands for development and Docker deployment

.PHONY: help docker-up docker-down docker-rebuild backend-dev frontend-dev seed-db pull-models clean

help:
	@echo "CEO Analytics Chatbot - Make Commands"
	@echo ""
	@echo "Docker Commands:"
	@echo "  make docker-up        - Start all services with Docker Compose"
	@echo "  make docker-down      - Stop all Docker services"
	@echo "  make docker-rebuild   - Rebuild and restart Docker services"
	@echo "  make docker-logs      - View Docker logs"
	@echo ""
	@echo "Development Commands:"
	@echo "  make backend-dev      - Run backend in development mode"
	@echo "  make frontend-dev     - Run frontend in development mode"
	@echo "  make seed-db          - Seed database with sample data"
	@echo "  make pull-models      - Pull Ollama models"
	@echo ""
	@echo "Utility Commands:"
	@echo "  make clean            - Clean up temporary files"
	@echo "  make test             - Run tests"

# Docker Commands
docker-up:
	@echo "🚀 Starting CEO Analytics Chatbot with Docker..."
	docker-compose up -d
	@echo "✅ Services started!"
	@echo "   - Frontend: http://localhost:5000"
	@echo "   - Backend:  http://localhost:8000"
	@echo "   - Docs:     http://localhost:8000/docs"

docker-down:
	@echo "🛑 Stopping Docker services..."
	docker-compose down
	@echo "✅ Services stopped"

docker-rebuild:
	@echo "🔨 Rebuilding Docker images..."
	docker-compose down
	docker-compose build --no-cache
	docker-compose up -d
	@echo "✅ Services rebuilt and started"

docker-logs:
	docker-compose logs -f

# Development Commands (Local)
backend-dev:
	@echo "🐍 Starting backend in development mode..."
	@echo "Creating virtual environment..."
	cd backend && python -m venv .venv
	@echo "Activating virtual environment..."
	cd backend && . .venv/bin/activate && pip install -r requirements.txt
	@echo "Starting FastAPI server..."
	cd backend && . .venv/bin/activate && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

frontend-dev:
	@echo "⚛️  Starting frontend in development mode..."
	cd client && npm install
	cd client && npm run dev

seed-db:
	@echo "🌱 Seeding database..."
	cd backend && python -m scripts.seed_database
	@echo "✅ Database seeded"

pull-models:
	@echo "📥 Pulling Ollama models..."
	ollama pull llama3.2:3b
	ollama pull llama3.1:8b
	ollama pull mistral:7b
	ollama pull qwen2:7b
	ollama pull phi3:3.8b
	ollama pull deepseek-r1:8b
	ollama pull sqlcoder
	ollama pull mxbai-embed-large
	@echo "✅ Models pulled"

# Utility Commands
clean:
	@echo "🧹 Cleaning up..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "✅ Cleaned"

test:
	@echo "🧪 Running tests..."
	cd backend && pytest tests/ -v
	@echo "✅ Tests complete"

# Quick start
start: docker-up
	@echo "✅ CEO Analytics Chatbot is running!"

stop: docker-down
