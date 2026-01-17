"""Project scaffolding functionality for Phoenix Framework"""

import os
from pathlib import Path


def scaffold_project(
    name: str,
    include_docker: bool = True,
    include_docker_compose: bool = True,
    include_sample_module: bool = True
):
    """
    Scaffold a complete Phoenix Framework project inside src/ directory
    
    Args:
        name: Project name
        include_docker: Include Dockerfile
        include_docker_compose: Include docker-compose.yml
        include_sample_module: Include a sample module
    """
    # Create src/ directory if it doesn't exist
    src_dir = Path("src")
    src_dir.mkdir(exist_ok=True)
    
    # Project will be created inside src/
    project_path = src_dir / name
    
    if project_path.exists():
        raise FileExistsError(f"Project directory already exists: {project_path}")
    
    project_path.mkdir(parents=True, exist_ok=True)
    
    # Create directory structure
    (project_path / "modules").mkdir(exist_ok=True)
    (project_path / "tests").mkdir(exist_ok=True)
    (project_path / "docs").mkdir(exist_ok=True)
    
    # Create root pyproject.toml
    with open(project_path / "pyproject.toml", "w") as f:
        f.write(f'''[project]
name = "{name}"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = [
    "job-server-core",
    "job-server-api",
    "job-server-cli"
]

[project.optional-dependencies]
test = [
    "pytest>=8.4.2",
    "pytest-asyncio>=1.2.0",
    "pytest-cov>=7.0.0",
    "httpx>=0.28.1",
]
dev = [
    "ruff>=0.1.0",
    "black>=23.0.0",
    "mypy>=1.0.0",
]

[tool.uv.workspace]
members = [
    "modules/*"
]

[tool.pytest.ini_options]
testpaths = ["tests", "modules/*/tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
asyncio_mode = "auto"
addopts = [
    "-v",
    "--strict-markers",
    "--tb=short",
]
''')
    
    # Create settings.toml
    with open(project_path / "settings.toml", "w") as f:
        f.write(f'''# {name} - Phoenix Framework Configuration

[job_server.api]
host = "127.0.0.1"
port = 8000

[job_server.celery]
broker_url = "redis://localhost:6379/0"
result_backend = "redis://localhost:6379/0"

# ========== SHARED DATASOURCES ==========
# These datasources are available to ALL modules via datasource_manager

[job_server.datasources]
  # Example: Shared user database accessible by all modules
  # [job_server.datasources.shared_users_db]
  # provider = "pgsql"
  # url = "postgresql+asyncpg://phoenix:phoenix_password@localhost/users_db"
  # database = "users_db"

# ========== CUSTOM SETTINGS ==========
[job_server.custom]
environment = "development"
log_level = "INFO"
''')
    
    # Create .env.example
    with open(project_path / ".env.example", "w") as f:
        f.write(f'''# {name} Environment Variables

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=phoenix
POSTGRES_PASSWORD=phoenix_password
POSTGRES_DB=phoenix_db

# API
API_HOST=0.0.0.0
API_PORT=8000

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Application
ENVIRONMENT=development
LOG_LEVEL=INFO
DEBUG=True
''')
    
    # Create .gitignore
    with open(project_path / ".gitignore", "w") as f:
        f.write('''# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
.venv/
ENV/
env/

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store

# Testing
.pytest_cache/
.coverage
htmlcov/
*.cover

# Environment
.env
settings.local.toml

# Database
*.db
*.sqlite

# Logs
*.log

# OS
Thumbs.db
''')
    
    # Create Makefile
    with open(project_path / "Makefile", "w") as f:
        f.write(f'''# {name} Makefile

.PHONY: help setup install test worker api dev clean

# Colors
BLUE := \\033[0;34m
GREEN := \\033[0;32m
YELLOW := \\033[0;33m
RED := \\033[0;31m
NC := \\033[0m

help: ## Show this help message
\t@echo "$(BLUE){name} - Phoenix Framework$(NC)"
\t@echo ""
\t@echo "Available commands:"
\t@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {{FS = ":.*?## "}}; {{printf "  $(GREEN)%-20s$(NC) %s\\n", $$1, $$2}}'

setup: ## Install uv and setup environment
\t@echo "$(BLUE)Setting up environment...$(NC)"
\tcurl -LsSf https://astral.sh/uv/install.sh | sh
\tuv venv
\t@echo "$(GREEN)✓ Setup complete$(NC)"
\t@echo "$(YELLOW)Run: source .venv/bin/activate$(NC)"

install: ## Install all packages
\t@echo "$(BLUE)Installing packages...$(NC)"
\tuv pip install -e .
\t@for module in modules/*; do \\
\t\tif [ -d "$$module" ] && [ -f "$$module/pyproject.toml" ]; then \\
\t\t\techo "$(BLUE)Installing $$module...$(NC)"; \\
\t\t\tuv pip install -e "$$module"; \\
\t\tfi; \\
\tdone
\t@echo "$(GREEN)✓ Installation complete$(NC)"

test: ## Run tests
\t@echo "$(BLUE)Running tests...$(NC)"
\tpytest tests/ -v
\t@echo "$(GREEN)✓ Tests complete$(NC)"

test-coverage: ## Run tests with coverage
\t@echo "$(BLUE)Running tests with coverage...$(NC)"
\tpytest tests/ --cov --cov-report=html --cov-report=term
\t@echo "$(GREEN)✓ Coverage report generated$(NC)"

worker: ## Start Celery worker
\t@echo "$(BLUE)Starting worker...$(NC)"
\tjob-server worker

api: ## Start API server
\t@echo "$(BLUE)Starting API server...$(NC)"
\tjob-server api

dev: ## Start development environment (requires Docker)
\t@echo "$(BLUE)Starting development environment...$(NC)"
\tdocker-compose up -d redis postgres
\t@echo "$(GREEN)✓ Redis and PostgreSQL started$(NC)"

stop: ## Stop development services
\t@echo "$(BLUE)Stopping services...$(NC)"
\tdocker-compose down
\t@echo "$(GREEN)✓ Services stopped$(NC)"

new-module: ## Create new module (usage: make new-module name=my-module)
\t@echo "$(BLUE)Creating module: $(name)$(NC)"
\tjob-server new-module $(name)

clean: ## Clean temporary files
\t@echo "$(BLUE)Cleaning...$(NC)"
\tfind . -type d -name "__pycache__" -exec rm -rf {{}} + 2>/dev/null || true
\tfind . -type d -name "*.egg-info" -exec rm -rf {{}} + 2>/dev/null || true
\tfind . -type d -name ".pytest_cache" -exec rm -rf {{}} + 2>/dev/null || true
\tfind . -type f -name "*.pyc" -delete
\t@echo "$(GREEN)✓ Cleaned$(NC)"

show-config: ## Show current configuration
\tjob-server show-config
''')
    
    # Create README.md
    with open(project_path / "README.md", "w") as f:
        f.write(f'''# {name}

Phoenix Framework project for background job processing.

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Install dependencies
make setup
source .venv/bin/activate
make install
```

### 2. Start Services

```bash
# Start Redis (required for Celery)
docker run -d -p 6379:6379 redis:alpine

# Or use docker-compose (if included)
docker-compose up -d

# Start worker (Terminal 1)
make worker

# Start API (Terminal 2)
make api
```

### 3. Create Your First Module

```bash
make new-module name=analytics
cd modules/analytics
uv pip install -e .
cd ../..
```

## 📦 Project Structure

```
{name}/
├── modules/              # Phoenix modules (jobs, APIs, etc.)
├── tests/                # Integration tests
├── docs/                 # Documentation
├── settings.toml         # Configuration
├── pyproject.toml        # Project metadata
├── Makefile              # Common tasks
└── .env.example          # Environment variables template
```

## 🛠️ Development

### Available Commands

```bash
make help              # Show all commands
make install           # Install all packages
make test              # Run tests
make worker            # Start Celery worker
make api               # Start FastAPI server
make new-module        # Create new module
make clean             # Clean temporary files
```

### Create a New Module

```bash
# Interactive mode
job-server new-module my-module

# With specific options
job-server new-module my-module --cli --api --migrations
```

## 🔧 Configuration

Edit `settings.toml` to configure:
- API settings (host, port)
- Celery broker (Redis)
- Shared datasources
- Custom application settings

## 📚 Documentation

- **Cross-Module Communication**: See project root `docs/CROSS_MODULE_COMMUNICATION.md`
- **Quick Reference**: See project root `docs/QUICK_REFERENCE_CROSS_MODULE.md`
- **Module Creation**: See project root `docs/NEW_MODULE_COMMAND.md`

## 🧪 Testing

```bash
# Run all tests
make test

# With coverage
make test-coverage
```

## 🐳 Docker

### Using Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Manual Docker

```bash
# Build image
docker build -t {name} .

# Run worker
docker run {name} worker

# Run API
docker run -p 8000:8000 {name} api
```

## 🌐 API

Once the API is running, visit:
- **Swagger Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Registry**: http://localhost:8000/registry/modules

## 📊 Monitoring

The framework includes built-in Prometheus metrics:
- **Metrics Endpoint**: http://localhost:8000/metrics
- **Job Metrics**: http://localhost:8000/job-metrics

## 🤝 Contributing

1. Create a new module for your feature
2. Write tests
3. Ensure all tests pass
4. Submit for review

## 📝 License

[Your License Here]
''')
    
    # Create Dockerfile if requested
    if include_docker:
        with open(project_path / "Dockerfile", "w") as f:
            f.write(f'''# Multi-stage Dockerfile for {name}

# Stage 1: Base image
FROM python:3.11-slim as base

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    build-essential \\
    curl \\
    git \\
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:$PATH"

WORKDIR /app

# Stage 2: Builder
FROM base as builder

# Copy project files
COPY pyproject.toml ./
COPY modules/ ./modules/
COPY settings.toml ./

# Install dependencies
RUN uv venv
RUN . .venv/bin/activate && \\
    uv pip install -e . && \\
    for module in modules/*; do \\
        if [ -f "$module/pyproject.toml" ]; then \\
            uv pip install -e "$module"; \\
        fi; \\
    done

# Stage 3: Worker
FROM base as worker

COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app /app

ENV PATH="/app/.venv/bin:$PATH"
ENV JOB_SERVER_CONFIG="/app/settings.toml"

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \\
    CMD celery -A job_server_core.celery_app inspect ping || exit 1

CMD ["job-server", "worker"]

# Stage 4: API
FROM base as api

COPY --from=builder /app/.venv /app/.venv
COPY --from=builder /app /app

ENV PATH="/app/.venv/bin:$PATH"
ENV JOB_SERVER_CONFIG="/app/settings.toml"

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \\
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["job-server", "api", "--host", "0.0.0.0", "--port", "8000"]
''')
    
    # Create docker-compose.yml if requested
    if include_docker_compose:
        with open(project_path / "docker-compose.yml", "w") as f:
            f.write(f'''version: '3.8'

services:
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: phoenix
      POSTGRES_PASSWORD: phoenix_password
      POSTGRES_DB: phoenix_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U phoenix"]
      interval: 10s
      timeout: 5s
      retries: 5

  worker:
    build:
      context: .
      target: worker
    depends_on:
      redis:
        condition: service_healthy
      postgres:
        condition: service_healthy
    environment:
      - CELERY_BROKER_URL=redis://redis:6379/0
      - CELERY_RESULT_BACKEND=redis://redis:6379/0
    volumes:
      - .:/app
    command: job-server worker

  api:
    build:
      context: .
      target: api
    depends_on:
      redis:
        condition: service_healthy
      postgres:
        condition: service_healthy
    ports:
      - "8000:8000"
    environment:
      - CELERY_BROKER_URL=redis://redis:6379/0
      - CELERY_RESULT_BACKEND=redis://redis:6379/0
    volumes:
      - .:/app
    command: job-server api --host 0.0.0.0 --port 8000

volumes:
  postgres_data:
''')
    
    # Create .dockerignore
    with open(project_path / ".dockerignore", "w") as f:
        f.write('''# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/
.venv/
venv/

# Git
.git/
.gitignore

# IDE
.vscode/
.idea/
*.swp

# Testing
.pytest_cache/
.coverage
htmlcov/

# Environment
.env
settings.local.toml

# Documentation
docs/

# CI/CD
.github/
''')
    
    # Create sample module if requested
    if include_sample_module:
        from job_server_cli.scaffold_module import scaffold_module
        
        # Change to project directory
        original_dir = Path.cwd()
        os.chdir(project_path)
        
        try:
            print("\n📦 Creating sample module 'hello-world'...")
            scaffold_module(
                name="hello-world",
                include_cli=True,
                include_api=True,
                include_migrations=False
            )
        finally:
            os.chdir(original_dir)
    
    # Print success message
    print(f"\n✅ Project '{name}' created successfully!\n")
    print("📋 What was created:")
    print(f"  • Project location: src/{name}/")
    print(f"  • Configuration: settings.toml")
    print(f"  • Build file: Makefile")
    print(f"  • Package file: pyproject.toml")
    print(f"  • Environment: .env.example")
    print(f"  • Git ignore: .gitignore")
    if include_docker:
        print(f"  • Docker: Dockerfile & .dockerignore")
    if include_docker_compose:
        print(f"  • Docker Compose: docker-compose.yml")
    if include_sample_module:
        print(f"  • Sample module: modules/hello-world/")
    
    print(f"\n📦 Next steps:\n")
    print(f"  1. Enter project directory:")
    print(f"     cd src/{name}\n")
    print(f"  2. Setup environment:")
    print(f"     make setup")
    print(f"     source .venv/bin/activate\n")
    print(f"  3. Install packages:")
    print(f"     make install\n")
    
    if include_docker_compose:
        print(f"  4. Start services with Docker:")
        print(f"     docker-compose up -d\n")
    else:
        print(f"  4. Start Redis:")
        print(f"     docker run -d -p 6379:6379 redis:alpine\n")
    
    print(f"  5. Start worker and API:")
    print(f"     make worker  # Terminal 1")
    print(f"     make api     # Terminal 2\n")
    
    if include_sample_module:
        print(f"  6. Test the sample module:")
        print(f"     curl http://localhost:8000/hello_world/\n")
    
    print(f"  7. Create your own module:")
    print(f"     make new-module name=my-module\n")
    
    print(f"📚 Check README.md for detailed instructions: src/{name}/README.md\n")
