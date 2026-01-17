# Makefile for Phoenix Framework

.PHONY: help setup install test lint format clean docker-build docker-up docker-down worker api

# Colors
BLUE := \033[0;34m
GREEN := \033[0;32m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(BLUE)Phoenix Framework - Available Commands$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

# Setup and Installation
setup: ## Run initial setup
	@echo "$(BLUE)Setting up Phoenix Framework...$(NC)"
	@./setup.sh

install: ## Install all packages
	@echo "$(BLUE)Installing packages...$(NC)"
	@uv sync
	@uv pip install -e ".[test,dev]"
	@echo "$(GREEN)✓ Installation complete$(NC)"

install-prod: ## Install production packages only
	@echo "$(BLUE)Installing production packages...$(NC)"
	@uv sync
	@echo "$(GREEN)✓ Production installation complete$(NC)"

# Development
dev: ## Start development environment
	@echo "$(BLUE)Starting development environment...$(NC)"
	@make docker-up profile=dev

worker: ## Start worker
	@echo "$(BLUE)Starting worker...$(NC)"
	@job-server worker

api: ## Start API server
	@echo "$(BLUE)Starting API server...$(NC)"
	@job-server api

# Testing
test: ## Run all tests
	@echo "$(BLUE)Running tests...$(NC)"
	@pytest -v

test-unit: ## Run unit tests only
	@pytest packages/*/tests/ -v

test-integration: ## Run integration tests
	@pytest tests/integration/ -v

test-coverage: ## Run tests with coverage
	@pytest --cov=job_server_core --cov=job_server_cli --cov=job_server_api --cov-report=html --cov-report=term

# Code Quality
lint: ## Run linting
	@echo "$(BLUE)Running linters...$(NC)"
	@ruff check .
	@mypy packages/

format: ## Format code
	@echo "$(BLUE)Formatting code...$(NC)"
	@black .
	@ruff check --fix .
	@echo "$(GREEN)✓ Formatting complete$(NC)"

check: lint test ## Run linting and tests

# Docker
docker-build: ## Build Docker images
	@echo "$(BLUE)Building Docker images...$(NC)"
	@docker-compose build
	@echo "$(GREEN)✓ Build complete$(NC)"

docker-up: ## Start Docker containers
	@echo "$(BLUE)Starting Docker containers...$(NC)"
	@docker-compose up -d
	@echo "$(GREEN)✓ Containers started$(NC)"
	@docker-compose ps

docker-up-dev: ## Start Docker containers with dev profile
	@echo "$(BLUE)Starting Docker containers (dev mode)...$(NC)"
	@docker-compose --profile dev up -d
	@echo "$(GREEN)✓ Containers started$(NC)"
	@docker-compose ps

docker-down: ## Stop Docker containers
	@echo "$(BLUE)Stopping Docker containers...$(NC)"
	@docker-compose down
	@echo "$(GREEN)✓ Containers stopped$(NC)"

docker-logs: ## View Docker logs
	@docker-compose logs -f

docker-ps: ## Show running containers
	@docker-compose ps

docker-clean: ## Clean Docker volumes and images
	@echo "$(RED)Cleaning Docker volumes and images...$(NC)"
	@docker-compose down -v
	@docker system prune -f
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

# Database
db-migrate: ## Run database migrations
	@echo "$(BLUE)Running migrations...$(NC)"
	@alembic upgrade head

db-reset: ## Reset database
	@echo "$(RED)Resetting database...$(NC)"
	@alembic downgrade base
	@alembic upgrade head
	@echo "$(GREEN)✓ Database reset$(NC)"

# Utilities
new-module: ## Create a new job module (usage: make new-module name=my-module)
	@echo "$(BLUE)Creating new module: $(name)$(NC)"
	@job-server new-module $(name)
	@echo "$(GREEN)✓ Module created$(NC)"

show-config: ## Show current configuration
	@job-server show-config

clean: ## Clean temporary files
	@echo "$(BLUE)Cleaning temporary files...$(NC)"
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	@rm -rf build/ dist/ .coverage htmlcov/
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

# Production
deploy: ## Deploy to production
	@echo "$(BLUE)Deploying to production...$(NC)"
	@./scripts/deploy.sh

deploy-staging: ## Deploy to staging
	@echo "$(BLUE)Deploying to staging...$(NC)"
	@VERSION=staging ./scripts/deploy.sh

# Monitoring
monitor: ## Open monitoring dashboards
	@echo "$(BLUE)Opening monitoring dashboards...$(NC)"
	@echo "API Docs:       http://localhost:8000/docs"
	@echo "Flower:         http://localhost:5555"
	@echo "Redis Commander: http://localhost:8081"
	@echo "pgAdmin:        http://localhost:5050"

health: ## Check health of services
	@echo "$(BLUE)Checking service health...$(NC)"
	@curl -f http://localhost:8000/health || echo "$(RED)API is down$(NC)"
	@docker-compose exec worker celery -A job_server_core.celery_app inspect ping || echo "$(RED)Worker is down$(NC)"
	@docker-compose exec redis redis-cli ping || echo "$(RED)Redis is down$(NC)"

# All-in-one commands
start: docker-up ## Start all services
	@echo "$(GREEN)✓ All services started$(NC)"
	@make monitor

stop: docker-down ## Stop all services
	@echo "$(GREEN)✓ All services stopped$(NC)"

restart: docker-down docker-up ## Restart all services
	@echo "$(GREEN)✓ Services restarted$(NC)"

# Documentation
docs: ## Build documentation
	@echo "$(BLUE)Building documentation...$(NC)"
	@cd docs && make html
	@echo "$(GREEN)✓ Documentation built$(NC)"

# Default target
.DEFAULT_GOAL := help
