# 🚀 Phoenix Framework - Project Scaffolding Guide

## Overview

The `job-server new-project` command creates a complete Phoenix Framework project from scratch, including all necessary configuration files, Docker setup, monitoring, and optionally a sample module.

---

## 📋 Table of Contents

1. [Command Usage](#command-usage)
2. [What Gets Created](#what-gets-created)
3. [Interactive vs Non-Interactive Mode](#interactive-vs-non-interactive-mode)
4. [Project Structure](#project-structure)
5. [Configuration Files](#configuration-files)
6. [Docker Setup](#docker-setup)
7. [Getting Started](#getting-started)
8. [Examples](#examples)

---

## Command Usage

### Basic Syntax

```bash
job-server new-project <project-name> [OPTIONS]
```

### Options

| Option | Description | Default |
|--------|-------------|---------|
| `--docker / --no-docker` | Include Dockerfile | `True` |
| `--docker-compose / --no-docker-compose` | Include docker-compose.yml | `True` |
| `--sample-module / --no-sample-module` | Include example module | `True` |
| `--interactive / --no-interactive` | Interactive mode with prompts | `True` |

---

## What Gets Created

### Always Created

Every project includes these essential files:

```
my-project/
├── modules/                    # Directory for job modules
├── tests/                      # Test files
│   ├── __init__.py
│   ├── test_basic.py
│   └── integration/
│       ├── __init__.py
│       └── test_workflow.py
├── docs/                       # Documentation
├── scripts/                    # Utility scripts
├── grafana/                    # Monitoring configs
│   └── provisioning/
│       ├── datasources/
│       │   └── prometheus.yml
│       └── dashboards/
│           └── dashboard.yml
├── pyproject.toml              # Project dependencies
├── settings.toml               # Phoenix configuration
├── prometheus.yml              # Metrics collection
├── Makefile                    # Build automation
├── .env.example                # Environment template
├── .gitignore                  # Git ignore rules
├── README.md                   # Project documentation
└── QUICKSTART.md               # Quick start guide
```

### Optional: Docker Files

With `--docker` (default: yes):

```
├── Dockerfile                  # Multi-stage Docker build
└── .dockerignore               # Docker ignore rules
```

### Optional: Docker Compose

With `--docker-compose` (default: yes):

```
└── docker-compose.yml          # Full stack deployment
```

### Optional: Sample Module

With `--sample-module` (default: yes):

```
└── modules/
    └── sample-module/
        ├── sample_module/
        │   ├── __init__.py     # Auto-registration
        │   ├── jobs.py         # Example jobs
        │   └── api.py          # Example API routes
        ├── pyproject.toml
        ├── settings.toml
        └── README.md
```

---

## Interactive vs Non-Interactive Mode

### Interactive Mode (Default)

Prompts you for each option:

```bash
$ job-server new-project my-project

🚀 Creating Phoenix Framework Project: my-project

  Include Dockerfile? [Y/n]:
  Include docker-compose.yml? [Y/n]:
  Include a sample module? [Y/n]:

📋 Configuration:
  • Dockerfile: ✓
  • docker-compose.yml: ✓
  • Sample module: ✓

Proceed with project creation? [Y/n]:
```

### Non-Interactive Mode

Specify all options via flags:

```bash
job-server new-project my-project \
  --docker \
  --docker-compose \
  --sample-module \
  --no-interactive
```

---

## Project Structure

### Detailed Structure

```
my-project/
│
├── modules/                    # Your job modules
│   └── sample-module/          # Example module (optional)
│       ├── sample_module/
│       │   ├── __init__.py     # Auto-registration with framework
│       │   ├── jobs.py         # Celery tasks
│       │   └── api.py          # FastAPI routes
│       ├── pyproject.toml      # Module dependencies
│       ├── settings.toml       # Module configuration
│       └── README.md
│
├── tests/                      # Test suite
│   ├── __init__.py
│   ├── test_basic.py           # Basic framework tests
│   └── integration/
│       ├── __init__.py
│       └── test_workflow.py    # Integration tests
│
├── docs/                       # Documentation directory
│
├── scripts/                    # Utility scripts
│
├── grafana/                    # Grafana configuration
│   └── provisioning/
│       ├── datasources/
│       │   └── prometheus.yml  # Prometheus datasource
│       └── dashboards/
│           └── dashboard.yml   # Dashboard config
│
├── Dockerfile                  # Multi-stage Docker build
│   # Stages: base, builder, worker, beat, api
│
├── docker-compose.yml          # Full stack deployment
│   # Services: redis, postgres, worker, beat, api, 
│   #          flower, prometheus, grafana
│
├── .dockerignore               # Docker build exclusions
│
├── Makefile                    # Build automation
│   # Commands: setup, install, test, worker, api,
│   #           start, stop, logs, clean
│
├── pyproject.toml              # Project dependencies
│   # Includes: job-server-core, job-server-api,
│   #          job-server-cli, test/dev dependencies
│
├── settings.toml               # Framework configuration
│   # Sections: api, celery, datasources, custom
│
├── prometheus.yml              # Prometheus scrape config
│
├── .env.example                # Environment variables template
│   # Variables: POSTGRES_*, MONGO_*, API_PORT,
│   #           CELERY_*, GRAFANA_*, etc.
│
├── .gitignore                  # Git ignore patterns
│
├── README.md                   # Project overview
│
└── QUICKSTART.md               # Quick start guide
```

---

## Configuration Files

### 1. `pyproject.toml` - Project Dependencies

```toml
[project]
name = "my-project"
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
```

**Purpose**: Defines project dependencies and development tools.

---

### 2. `settings.toml` - Framework Configuration

```toml
# Phoenix Framework Configuration

[job_server.api]
host = "127.0.0.1"
port = 8000

[job_server.celery]
broker_url = "redis://localhost:6379/0"
result_backend = "redis://localhost:6379/0"

[job_server.datasources]
  # Shared datasources for all modules
  # [job_server.datasources.shared_db]
  # provider = "pgsql"
  # url = "postgresql+asyncpg://phoenix:phoenix_password@localhost/shared_db"

[job_server.custom]
environment = "development"
log_level = "INFO"
max_retry_attempts = 3
```

**Purpose**: 
- API and Celery configuration
- Shared datasources (accessible by all modules)
- Custom application settings

---

### 3. `.env.example` - Environment Variables

```bash
# PostgreSQL
POSTGRES_USER=phoenix
POSTGRES_PASSWORD=phoenix_password
POSTGRES_DB=phoenix_db

# MongoDB
MONGO_USER=phoenix
MONGO_PASSWORD=phoenix_password

# API
API_PORT=8000

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Monitoring
GRAFANA_ADMIN_PASSWORD=admin

# Application
ENVIRONMENT=development
LOG_LEVEL=INFO
```

**Purpose**: Template for environment-specific configuration.

**Usage**:
```bash
cp .env.example .env
# Edit .env with your values
```

---

### 4. `Makefile` - Build Automation

Provides convenient commands:

```bash
make help              # Show all commands
make setup             # Initial setup
make install           # Install dependencies
make install-modules   # Install all modules
make test              # Run tests
make worker            # Start worker
make api               # Start API
make start             # Start all services (Docker)
make stop              # Stop all services
make logs              # View logs
make clean             # Clean temporary files
```

---

## Docker Setup

### Dockerfile - Multi-Stage Build

The Dockerfile includes multiple stages for optimization:

1. **base** - Python + uv
2. **builder** - Install dependencies
3. **worker** - Celery worker
4. **beat** - Celery scheduler
5. **api** - FastAPI server

**Benefits**:
- Smaller final images
- Faster builds (layer caching)
- Separate services from one Dockerfile

---

### docker-compose.yml - Full Stack

Includes all necessary services:

#### Core Services

- **redis** - Message broker and result backend
- **postgres** - Primary database
- **worker** - Celery worker for background jobs
- **beat** - Celery beat scheduler
- **api** - FastAPI REST API

#### Monitoring Services

- **flower** - Celery monitoring (port 5555)
- **prometheus** - Metrics collection (port 9090)
- **grafana** - Dashboards and visualization (port 3000)

#### Health Checks

All services include health checks for reliability:

```yaml
healthcheck:
  test: ["CMD", "redis-cli", "ping"]
  interval: 10s
  timeout: 5s
  retries: 5
```

---

## Getting Started

### Step 1: Create Project

```bash
job-server new-project my-awesome-project
```

Output:
```
🚀 Creating Phoenix Framework Project: my-awesome-project

  Include Dockerfile? [Y/n]: y
  Include docker-compose.yml? [Y/n]: y
  Include a sample module? [Y/n]: y

📋 Configuration:
  • Dockerfile: ✓
  • docker-compose.yml: ✓
  • Sample module: ✓

Proceed with project creation? [Y/n]: y

🏗️  Scaffolding Phoenix Framework project: my-awesome-project
============================================================

📁 Creating directory structure...
  ✓ modules/
  ✓ tests/integration/
  ✓ docs/
  ...

✅ Project 'my-awesome-project' created successfully!
```

---

### Step 2: Setup Environment

```bash
cd my-awesome-project

# Copy environment file
cp .env.example .env

# Edit if needed
nano .env
```

---

### Step 3: Choose Your Path

#### Option A: Docker (Recommended)

```bash
# Start everything
make start

# View logs
make logs

# Access services
open http://localhost:8000/docs    # API
open http://localhost:5555         # Flower
open http://localhost:3000         # Grafana
```

#### Option B: Local Development

```bash
# Create virtual environment
uv venv
source .venv/bin/activate

# Install dependencies
uv pip install -e .

# Install sample module
cd modules/sample-module
uv pip install -e .
cd ../..

# Start Redis
docker run -d -p 6379:6379 redis:alpine

# Start worker (Terminal 1)
job-server worker

# Start API (Terminal 2)
job-server api
```

---

### Step 4: Test It

```bash
# Check health
curl http://localhost:8000/health

# List modules
curl http://localhost:8000/registry/modules

# Trigger sample job
curl -X POST http://localhost:8000/jobs/trigger \
  -H "Content-Type: application/json" \
  -d '{"task_name": "sample_module.hello", "kwargs": {"name": "World"}}'
```

---

## Examples

### Example 1: Minimal Project (No Docker)

```bash
job-server new-project minimal-project \
  --no-docker \
  --no-docker-compose \
  --no-sample-module \
  --no-interactive
```

Creates:
- Core configuration files
- Makefile
- Documentation
- No Docker files
- No sample module

---

### Example 2: Full-Featured Project

```bash
job-server new-project full-stack \
  --docker \
  --docker-compose \
  --sample-module \
  --no-interactive
```

Creates:
- Everything included
- Docker + docker-compose
- Sample module
- Full monitoring stack

---

### Example 3: API-Only Project

```bash
job-server new-project api-project

# Then create API-focused modules
cd api-project
job-server new-module users --api --no-cli --migrations
job-server new-module orders --api --no-cli --migrations
```

---

## Monitoring & Observability

### Prometheus

- **URL**: http://localhost:9090
- **Purpose**: Metrics collection
- **Metrics Exposed**:
  - `job_execution_total` - Total job executions
  - `job_duration_seconds` - Job execution time
  - `job_error_total` - Job failures
  - `active_jobs_gauge` - Currently running jobs

### Grafana

- **URL**: http://localhost:3000
- **Login**: admin/admin
- **Datasource**: Prometheus (pre-configured)
- **Features**:
  - Job execution dashboards
  - Error rate tracking
  - Performance metrics
  - Custom alerts

### Flower

- **URL**: http://localhost:5555
- **Purpose**: Celery monitoring
- **Features**:
  - Active tasks
  - Worker status
  - Task history
  - Broker monitoring

---

## Adding New Modules

After project creation, easily add new modules:

```bash
cd my-project

# Create new module
job-server new-module analytics --api --migrations

# Install it
cd modules/analytics
uv pip install -e .
cd ../..

# Restart worker (if running)
docker-compose restart worker
# OR
# Ctrl+C and restart: job-server worker
```

Module is automatically:
- Registered with the framework
- Discovered by the API
- Available for cross-module communication

---

## Testing

### Run All Tests

```bash
make test
```

### Run with Coverage

```bash
pytest --cov --cov-report=html
```

### Run Specific Tests

```bash
pytest tests/test_basic.py -v
pytest tests/integration/ -v
```

---

## Deployment

### Development

```bash
make start
```

### Production

1. **Update settings**:
   - Edit `settings.toml` for production
   - Update `.env` with production credentials

2. **Build images**:
   ```bash
   docker-compose build
   ```

3. **Deploy**:
   ```bash
   docker-compose up -d
   ```

4. **Monitor**:
   ```bash
   docker-compose logs -f
   make logs
   ```

---

## Troubleshooting

### Issue: Module not found

**Solution**:
```bash
cd modules/my-module
uv pip install -e .
cd ../..

# Verify
curl http://localhost:8000/registry/modules
```

### Issue: Worker not picking up jobs

**Solution**:
```bash
# Restart worker after adding modules
docker-compose restart worker
# OR
job-server worker  # Stop and restart
```

### Issue: Database connection failed

**Solution**:
```bash
# Check if postgres is running
docker-compose ps postgres

# View logs
docker-compose logs postgres

# Restart
docker-compose restart postgres
```

---

## Best Practices

### 1. Environment Management
- ✅ Use `.env` for environment-specific config
- ✅ Never commit `.env` to git
- ✅ Keep `.env.example` updated

### 2. Module Organization
- ✅ One module per domain/feature
- ✅ Keep modules small and focused
- ✅ Document module dependencies

### 3. Configuration
- ✅ Use `settings.toml` for shared datasources
- ✅ Use module `settings.toml` for module-specific config
- ✅ Environment variables override TOML settings

### 4. Docker
- ✅ Use `make start` for consistent commands
- ✅ Always check logs: `make logs`
- ✅ Clean up volumes: `docker-compose down -v`

### 5. Testing
- ✅ Write tests for each module
- ✅ Use integration tests for workflows
- ✅ Run tests before deploying

---

## Next Steps

1. ✅ **Create your project**: `job-server new-project my-project`
2. ✅ **Read the generated README.md**
3. ✅ **Follow QUICKSTART.md**
4. ✅ **Create your first module**: `job-server new-module my-module`
5. ✅ **Explore the sample module** (if included)
6. ✅ **Set up monitoring** and dashboards
7. ✅ **Read cross-module communication docs**

---

## Summary

The `new-project` command provides:

- ✅ Complete project structure
- ✅ Docker setup (optional)
- ✅ Monitoring stack (Prometheus + Grafana)
- ✅ Sample module (optional)
- ✅ Comprehensive documentation
- ✅ Build automation (Makefile)
- ✅ Testing framework
- ✅ Production-ready configuration

**You're ready to build amazing job processing applications! 🚀**
