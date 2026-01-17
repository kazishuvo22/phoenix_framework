# nn_project Makefile

.PHONY: help setup install test worker api dev clean

# Colors
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m

help: ## Show this help message
	@echo "$(BLUE)nn_project - Phoenix Framework$(NC)"
	@echo ""
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

setup: ## Install uv and setup environment
	@echo "$(BLUE)Setting up environment...$(NC)"
	curl -LsSf https://astral.sh/uv/install.sh | sh
	uv venv
	@echo "$(GREEN)✓ Setup complete$(NC)"
	@echo "$(YELLOW)Run: source .venv/bin/activate$(NC)"

install: ## Install all packages
	@echo "$(BLUE)Installing packages...$(NC)"
	uv pip install -e .
	@for module in modules/*; do \
		if [ -d "$$module" ] && [ -f "$$module/pyproject.toml" ]; then \
			echo "$(BLUE)Installing $$module...$(NC)"; \
			uv pip install -e "$$module"; \
		fi; \
	done
	@echo "$(GREEN)✓ Installation complete$(NC)"

test: ## Run tests
	@echo "$(BLUE)Running tests...$(NC)"
	pytest tests/ -v
	@echo "$(GREEN)✓ Tests complete$(NC)"

test-coverage: ## Run tests with coverage
	@echo "$(BLUE)Running tests with coverage...$(NC)"
	pytest tests/ --cov --cov-report=html --cov-report=term
	@echo "$(GREEN)✓ Coverage report generated$(NC)"

worker: ## Start Celery worker
	@echo "$(BLUE)Starting worker...$(NC)"
	job-server worker

api: ## Start API server
	@echo "$(BLUE)Starting API server...$(NC)"
	job-server api

dev: ## Start development environment (requires Docker)
	@echo "$(BLUE)Starting development environment...$(NC)"
	docker-compose up -d redis postgres
	@echo "$(GREEN)✓ Redis and PostgreSQL started$(NC)"

stop: ## Stop development services
	@echo "$(BLUE)Stopping services...$(NC)"
	docker-compose down
	@echo "$(GREEN)✓ Services stopped$(NC)"

new-module: ## Create new module (usage: make new-module name=my-module)
	@echo "$(BLUE)Creating module: $(name)$(NC)"
	job-server new-module $(name)

clean: ## Clean temporary files
	@echo "$(BLUE)Cleaning...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "$(GREEN)✓ Cleaned$(NC)"

show-config: ## Show current configuration
	job-server show-config
