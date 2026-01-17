# 🔥 Phoenix Framework - Complete Project Overview

**A modular, async-capable job processing framework with cross-module communication**

[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Framework](https://img.shields.io/badge/framework-FastAPI%20%7C%20Celery-green.svg)](https://fastapi.tiangolo.com/)
[![Database](https://img.shields.io/badge/database-PostgreSQL-336791.svg)](https://www.postgresql.org/)

---

## 📋 Table of Contents

- [What is Phoenix?](#what-is-phoenix)
- [Key Features](#key-features)
- [Architecture Overview](#architecture-overview)
- [Project Structure](#project-structure)
- [Core Components](#core-components)
- [Module System](#module-system)
- [Cross-Module Communication](#cross-module-communication)
- [Quick Start](#quick-start)
- [Technology Stack](#technology-stack)
- [Documentation](#documentation)

---

## 🎯 What is Phoenix?

Phoenix is a **production-ready, modular job processing framework** that enables teams to:

- 📦 Build **isolated, pluggable modules** for different business domains
- 🔗 Share data **across modules** while maintaining isolation
- 📊 Monitor jobs with **built-in Prometheus metrics** and Grafana dashboards
- ⚡ Write **async-capable jobs** for high performance
- 🚀 Deploy with **Docker** or run locally for development
- 🔄 Manage **database migrations** per module with Alembic
- 🌐 Expose **REST APIs** for job management and module interaction

**Think of it as:** A microservices architecture for background jobs, where each module is a mini-application that can communicate with others.

---

## ✨ Key Features

### 🏗️ **Modular Architecture**
- **Plugin-based system** - Modules auto-discover via Python entry points
- **Isolated modules** - Each module has its own settings, database, and code
- **Cross-module access** - Modules can share data when needed via registry

### 🔄 **Three-Tier Datasource System**
1. **Shared Framework Datasources** - Common data accessible by all modules
2. **Module-Specific Datasources** - Each module manages its own databases
3. **Cross-Module Registry** - Modules can access each other's datasources and settings

### ⚡ **Async Support**
- **AsyncIO-based jobs** - Write `async def` job functions
- **AsyncPG** for PostgreSQL - High-performance async database driver
- **Event loop handling** - Automatic async execution in Celery workers

### 📊 **Built-in Observability**
- **Prometheus metrics** - Job execution, duration, errors, failures
- **Grafana dashboards** - Pre-configured visualizations
- **Health checks** - Worker and API health endpoints
- **MonitoredJob base class** - Automatic metrics collection

### 🛠️ **Developer Experience**
- **CLI scaffolding** - `job-server new-module` creates complete module structure
- **Auto-registration** - Modules register on import, no config needed
- **Testing harness** - Run jobs in-process for testing
- **Interactive CLI** - Typer-based commands for operations

### 🚀 **Production Ready**
- **Docker multi-stage builds** - Optimized images for worker/API
- **Docker Compose** - Full stack with Redis, PostgreSQL, monitoring
- **Migration system** - Alembic per module for schema management
- **Environment configs** - Separate settings for dev/prod

---

## 🏛️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     PHOENIX FRAMEWORK                           │
│                                                                 │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────────┐    │
│  │   FastAPI   │  │    Celery    │  │  Module Registry   │    │
│  │     API     │  │   Workers    │  │  (Cross-Module)    │    │
│  └─────────────┘  └──────────────┘  └────────────────────┘    │
│         │                 │                    │               │
│         └─────────────────┴────────────────────┘               │
│                           │                                     │
└───────────────────────────┼─────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
┌───────────────┐   ┌───────────────┐   ┌───────────────┐
│   MODULE A    │   │   MODULE B    │   │   MODULE C    │
│               │   │               │   │               │
│ • Jobs        │   │ • Jobs        │   │ • Jobs        │
│ • API Routes  │   │ • API Routes  │   │ • API Routes  │
│ • CLI Cmds    │   │ • CLI Cmds    │   │ • CLI Cmds    │
│ • Database    │   │ • Database    │   │ • Database    │
│ • Migrations  │   │ • Migrations  │   │ • Migrations  │
└───────────────┘   └───────────────┘   └───────────────┘
        │                   │                   │
        └───────────────────┴───────────────────┘
                            │
                    Cross-Module Access
                            │
                            ▼
                ┌──────────────────────┐
                │  Shared Datasources  │
                │  (PostgreSQL, Redis) │
                └──────────────────────┘
```

### **Data Flow**

1. **API Request** → FastAPI endpoint
2. **Trigger Job** → Celery task queued in Redis
3. **Worker Picks Up** → Job executed with monitoring
4. **Access Data** → From own DB, other modules, or shared DB
5. **Return Result** → Stored in Redis result backend
6. **Metrics Collected** → Prometheus scrapes metrics
7. **Visualize** → Grafana displays dashboards

---

## 📁 Project Structure

```
phoenix-framework/
│
├── packages/                          # Core framework packages
│   ├── core/                          # Framework core
│   │   └── job_server_core/
│   │       ├── jobs/                  # Job base classes
│   │       │   ├── base_job.py        # Base async job
│   │       │   └── monitored_job.py   # Job with metrics
│   │       ├── datasources/           # Database management
│   │       │   └── manager.py         # Connection manager
│   │       ├── migrations/            # Migration system
│   │       │   └── manager.py         # Migration manager
│   │       ├── testing/               # Test utilities
│   │       │   └── harness.py         # Job testing harness
│   │       ├── config.py              # TOML configuration
│   │       ├── celery_app.py          # Celery setup
│   │       ├── worker.py              # Worker process
│   │       ├── scheduler.py           # Job scheduling
│   │       ├── framework.py           # Main exports
│   │       └── module_registry.py     # Cross-module registry ⭐
│   │
│   ├── api/                           # REST API package
│   │   └── job_server_api/
│   │       └── main.py                # FastAPI app with auto-discovery
│   │
│   └── cli/                           # CLI tools package
│       └── job_server_cli/
│           ├── main.py                # CLI commands
│           └── migrations.py          # Migration commands
│
├── modules/                           # Pluggable job modules
│   ├── my-module/                     # Example module
│   │   ├── my_module/
│   │   │   ├── __init__.py           # Auto-registration ⭐
│   │   │   ├── jobs.py               # Background jobs
│   │   │   ├── api.py                # API endpoints
│   │   │   ├── cli.py                # CLI commands
│   │   │   └── models.py             # Database models
│   │   ├── migrations/               # Alembic migrations
│   │   │   ├── versions/             # Migration files
│   │   │   ├── env.py                # Migration environment
│   │   │   └── script.py.mako        # Migration template
│   │   ├── settings.toml             # Module configuration ⭐
│   │   ├── alembic.ini               # Alembic config
│   │   ├── pyproject.toml            # Package definition
│   │   └── README.md                 # Module docs
│   │
│   └── my-test-module/               # Another example module
│       └── [same structure as above]
│
├── tests/                            # Test suite
│   ├── integration/                  # Integration tests
│   │   └── test_full_workflow.py
│   ├── test_api_usage.py
│   └── test_cross_module.py          # Cross-module tests ⭐
│
├── docs/                             # Documentation
│   ├── CROSS_MODULE_COMMUNICATION.md # Cross-module guide ⭐
│   ├── QUICK_REFERENCE_CROSS_MODULE.md
│   ├── IMPLEMENTATION_SUMMARY.md
│   ├── ARCHITECTURE_DIAGRAM.txt
│   └── NEW_MODULE_COMMAND.md
│
├── grafana/                          # Monitoring setup
│   └── provisioning/
│       ├── dashboards/               # Grafana dashboards
│       └── datasources/              # Prometheus config
│
├── scripts/                          # Utility scripts
│   ├── deploy.sh
│   ├── add_migration_system.sh
│   └── fix_*.sh
│
├── settings.toml                     # Root framework config ⭐
├── settings.production.toml          # Production settings
├── docker-compose.yml                # Full stack setup
├── Dockerfile                        # Multi-stage build
├── pyproject.toml                    # Workspace config
├── Makefile                          # Common commands
├── setup.sh                          # Setup script
├── QUICKSTART.md                     # Quick start guide
├── CROSS_MODULE_SOLUTION.md          # Cross-module solution ⭐
└── README.md                         # This file
```

**⭐ = Key files for cross-module communication**

---

## 🧩 Core Components

### 1. **Framework Core** (`packages/core/job_server_core/`)

#### **Configuration System** (`config.py`)
- TOML-based configuration
- Environment-specific settings (dev/prod)
- Pydantic models for validation
- Auto-loading from `JOB_SERVER_CONFIG` env var

#### **Job System** (`jobs/`)
- **`BaseJob`** - Async support for Celery tasks
- **`MonitoredJob`** - Automatic Prometheus metrics
- Async/await compatible
- Error tracking and retry logic

#### **Datasource Manager** (`datasources/manager.py`)
- Multi-database support (PostgreSQL, MongoDB, MySQL)
- AsyncIO connection pooling
- Session management
- Supports SQLAlchemy and Motor (MongoDB)

#### **Module Registry** (`module_registry.py`) ⭐
- Auto-discovery of module settings
- Cross-module datasource access
- Settings sharing between modules
- Debugging utilities

#### **Migration System** (`migrations/`)
- Alembic-based migrations
- Per-module migration tracking
- Auto-migration generation
- Version management

#### **Testing Harness** (`testing/harness.py`)
- In-process job execution
- Mock Celery for tests
- Synchronous job testing
- Fixture support

---

### 2. **REST API** (`packages/api/job_server_api/`)

#### **Auto-Discovery System**
- Discovers API routers from installed modules via entry points
- Dynamically includes module routes
- No central registration needed

#### **Core Endpoints**
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API info and module list |
| `/health` | GET | Health check |
| `/config` | GET | Configuration view |
| `/tasks` | GET | List registered tasks |
| `/jobs/trigger` | POST | Trigger a job |
| `/jobs/{task_id}/status` | GET | Job status |
| `/jobs/{task_id}/result` | GET | Job result (blocking) |
| `/jobs/{task_id}` | DELETE | Cancel job |
| `/workers` | GET | Worker statistics |
| `/modules` | GET | List job modules |
| `/metrics` | GET | Prometheus metrics |
| `/job-metrics` | GET | Job-specific metrics |

#### **Registry Endpoints** ⭐
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/registry/modules` | GET | List registered modules with details |
| `/registry/datasources` | GET | Show all datasources (shared + module) |

---

### 3. **CLI Tools** (`packages/cli/job_server_cli/`)

#### **Commands**

```bash
# Server commands
job-server worker              # Start Celery worker
job-server beat                # Start scheduler
job-server api                 # Start FastAPI server

# Configuration
job-server show-config         # Display current config

# Migrations
job-server migrate <module> --message "msg" --auto
job-server migrate-up <module>
job-server migrate-down <module>

# Module creation ⭐
job-server new-module <name> [--cli] [--api] [--migrations]
```

#### **New Module Command** ⭐
- Jobs always included (mandatory)
- Optional: CLI, API, Migrations
- Auto-registration code generated
- Cross-module examples included
- Interactive or non-interactive mode

---

## 🔌 Module System

### **What is a Module?**

A module is a **self-contained package** that provides:
- **Jobs** - Background tasks (always included)
- **API Routes** - REST endpoints (optional)
- **CLI Commands** - Command-line tools (optional)
- **Database Models** - SQLAlchemy models (optional)
- **Migrations** - Schema management (optional)
- **Settings** - Configuration (always included)

### **Module Structure**

```
my-module/
├── my_module/
│   ├── __init__.py           # Auto-registration
│   ├── jobs.py               # ✅ Always included
│   ├── api.py                # Optional
│   ├── cli.py                # Optional
│   └── models.py             # Optional (with migrations)
├── migrations/               # Optional
├── settings.toml             # ✅ Always included
├── pyproject.toml            # ✅ Always included
└── README.md                 # ✅ Always included
```

### **Auto-Registration** ⭐

Every module automatically registers with the framework:

```python
# my_module/__init__.py
from pathlib import Path
from job_server_core.module_registry import auto_register_module

__version__ = "0.1.0"

# Auto-register this module
auto_register_module("my_module", Path(__file__).parent.parent)
```

### **Entry Points**

Modules declare their components in `pyproject.toml`:

```toml
[project.entry-points."job_server.jobs"]
my-module = "my_module.jobs"

[project.entry-points."job_server.api"]
my-module = "my_module.api"

[project.scripts]
my-module = "my_module.cli:main"
```

---

## 🔗 Cross-Module Communication

### **The Problem**
How do modules share data when each has its own database and settings?

### **The Solution: Three-Tier Architecture** ⭐

#### **Tier 1: Shared Framework Datasources**
Common data accessible by all modules

```toml
# settings.toml (root)
[job_server.datasources.shared_users_db]
provider = "pgsql"
url = "postgresql+asyncpg://phoenix:phoenix@localhost/shared_db"
```

```python
from job_server_core.framework import datasource_manager

session = await datasource_manager.get_session("shared_users_db")
```

#### **Tier 2: Module-Specific Datasources**
Each module's isolated database

```toml
# modules/my-module/settings.toml
[datasources.main_db]
provider = "pgsql"
url = "postgresql+asyncpg://phoenix:phoenix@localhost/my_module_db"
```

```python
from job_server_core.module_registry import module_registry

session = await module_registry.get_module_session("my_module", "main_db")
```

#### **Tier 3: Cross-Module Access** ⭐
Access other modules' datasources and settings

```python
from job_server_core.module_registry import module_registry

# Access another module's database
other_db = await module_registry.get_module_session("other_module", "main_db")

# Access another module's settings
api_key = module_registry.get_module_setting("other_module", "api_key")
```

### **Example: Multi-Module Workflow**

```python
@celery_app.task(bind=True, base=MonitoredJob)
async def analytics_workflow(self, user_id: int):
    # Get user from user_module
    user_db = await module_registry.get_module_session("user_module", "main_db")
    user = await user_db.execute(select(User).where(User.id == user_id))
    
    # Get orders from order_module
    order_db = await module_registry.get_module_session("order_module", "main_db")
    orders = await order_db.execute(select(Order).where(Order.user_id == user_id))
    
    # Store analytics in own database
    analytics_db = await module_registry.get_module_session("analytics_module", "analytics_db")
    await analytics_db.execute(insert(Analytics).values(...))
    
    return {"user_id": user_id, "orders_analyzed": len(orders)}
```

**See:** [`docs/CROSS_MODULE_COMMUNICATION.md`](docs/CROSS_MODULE_COMMUNICATION.md)

---

## 🚀 Quick Start

### **Prerequisites**
- Python 3.10+
- Docker (for Redis/databases)
- Git

### **1. Clone & Setup**

```bash
git clone https://github.com/yourusername/phoenix-framework.git
cd phoenix-framework

# Run setup script
chmod +x setup.sh
./setup.sh

# Activate virtual environment
source .venv/bin/activate
```

### **2. Start Redis**

```bash
docker run -d --name phoenix-redis -p 6379:6379 redis:alpine
```

### **3. Create a Module**

```bash
job-server new-module analytics --api --migrations

# Install it
cd modules/analytics
uv pip install -e .
cd ../..

# Create migration
job-server migrate analytics --message "initial schema" --auto
job-server migrate-up analytics
```

### **4. Start Services**

```bash
# Terminal 1 - Worker
job-server worker

# Terminal 2 - API
job-server api
```

### **5. Test It**

```bash
# Via API
curl http://localhost:8000/analytics_module/

# Trigger a job
curl -X POST http://localhost:8000/jobs/trigger \
  -H "Content-Type: application/json" \
  -d '{"task_name": "analytics_module.hello", "kwargs": {"name": "Phoenix"}}'

# Check registry
curl http://localhost:8000/registry/modules | jq
```

### **6. View Metrics**

- API Docs: http://localhost:8000/docs
- Metrics: http://localhost:8000/metrics
- Job Metrics: http://localhost:8000/job-metrics

---

## 🛠️ Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Job Queue** | Celery | Distributed task queue |
| **Message Broker** | Redis | Task queuing and results |
| **Web Framework** | FastAPI | REST API server |
| **Database** | PostgreSQL | Primary data storage |
| **Async Driver** | AsyncPG | Async PostgreSQL client |
| **ORM** | SQLAlchemy 2.0 | Database models |
| **Migrations** | Alembic | Schema versioning |
| **Config** | TOML | Configuration files |
| **Validation** | Pydantic | Settings validation |
| **Package Manager** | uv (Astral) | Fast Python package manager |
| **CLI** | Typer | Command-line interface |
| **Monitoring** | Prometheus | Metrics collection |
| **Visualization** | Grafana | Dashboards |
| **Testing** | pytest | Test framework |
| **Async Testing** | pytest-asyncio | Async test support |
| **Containerization** | Docker | Application packaging |
| **Orchestration** | Docker Compose | Multi-container apps |

---

## 📚 Documentation

### **Core Documentation**
- 📖 [QUICKSTART.md](QUICKSTART.md) - Get started in 5 minutes
- 🏗️ [ARCHITECTURE_DIAGRAM.txt](docs/ARCHITECTURE_DIAGRAM.txt) - Visual architecture
- 📦 [NEW_MODULE_COMMAND.md](docs/NEW_MODULE_COMMAND.md) - Module creation guide

### **Cross-Module System** ⭐
- 🔗 [CROSS_MODULE_SOLUTION.md](CROSS_MODULE_SOLUTION.md) - Complete solution
- 📘 [CROSS_MODULE_COMMUNICATION.md](docs/CROSS_MODULE_COMMUNICATION.md) - Full guide
- 📝 [QUICK_REFERENCE_CROSS_MODULE.md](docs/QUICK_REFERENCE_CROSS_MODULE.md) - Quick reference
- 🔧 [IMPLEMENTATION_SUMMARY.md](docs/IMPLEMENTATION_SUMMARY.md) - Implementation details

### **Module Examples**
- `modules/my-module/` - Complete example module
- `modules/my-test-module/` - Module with cross-module examples
- `modules/my-test-module/my_test_module/cross_module_example.py` - Working examples

---

## 🎯 Use Cases

### **1. Microservices-Style Job Processing**
Multiple teams contributing isolated modules to a shared platform

### **2. Multi-Tenant SaaS Background Jobs**
Each tenant/feature as a separate module

### **3. Data Pipeline Platform**
ETL jobs as pluggable modules with cross-module data sharing

### **4. Internal Tools Platform**
Each team contributes automation modules

### **5. Scheduled Task Framework**
Cron-like jobs with better observability and management

### **6. Event-Driven Architecture**
Modules react to events from other modules

---

## 🔍 Key Concepts

### **1. Auto-Discovery**
Modules self-register via Python entry points - no central configuration needed

### **2. Module Isolation**
Each module has its own:
- Database schema (via migrations)
- Configuration (settings.toml)
- Codebase (Python package)
- API routes (namespace)
- CLI commands

### **3. Cross-Module Communication** ⭐
Modules can access each other's:
- Datasources (databases)
- Settings (configuration)
- While maintaining isolation

### **4. Three-Tier Datasources**
1. Shared (framework level)
2. Module-specific (isolated)
3. Cross-module (controlled sharing)

### **5. Monitoring-First**
Every job automatically tracked:
- Execution count
- Duration histogram
- Error rate
- Consecutive failures

### **6. Async by Default**
Jobs can be `async def` for high performance I/O operations

---

## 📊 Monitoring & Observability

### **Prometheus Metrics**

**Job Metrics:**
- `job_execution_total` - Job execution counter
- `job_duration_seconds` - Job duration histogram
- `job_errors_total` - Job error counter
- `job_active` - Currently active jobs gauge
- `job_consecutive_failures` - Consecutive failure tracking

**System Metrics:**
- Worker health
- Queue depth
- Task latency
- API request rate

### **Grafana Dashboards**

Pre-configured dashboards for:
- Job execution trends
- Error rates
- Performance metrics
- Worker statistics

**Access:** http://localhost:3000 (when using Docker Compose)

---

## 🐳 Deployment

### **Docker Compose** (Development/Testing)

```bash
# Start full stack
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop
docker-compose down
```

**Includes:**
- Redis (message broker)
- PostgreSQL (database)
- Worker (Celery)
- API (FastAPI)
- Prometheus (metrics)
- Grafana (dashboards)

### **Docker Multi-Stage** (Production)

```bash
# Build images
docker build --target worker -t phoenix-worker .
docker build --target api -t phoenix-api .

# Run
docker run -d phoenix-worker
docker run -d -p 8000:8000 phoenix-api
```

### **Kubernetes** (Coming Soon)
Helm charts for production deployment

---

## 🧪 Testing

### **Run Tests**

```bash
# All tests
pytest tests/ -v

# Specific test file
pytest tests/test_cross_module.py -v

# With coverage
pytest tests/ --cov=job_server_core --cov-report=html

# Integration tests only
pytest tests/integration/ -v
```

### **Test a Module**

```python
from job_server_core.testing.harness import JobRunner

runner = JobRunner()
result = runner.run_job_in_process(
    "my_module.jobs.my_job",
    arg1="value1"
)
print(result)
```

---

## 🛡️ Best Practices

### **Module Design**
1. ✅ Keep modules focused on single domain
2. ✅ Use cross-module access sparingly
3. ✅ Document dependencies in README
4. ✅ Version your modules independently

### **Cross-Module Communication**
1. ✅ Use shared datasources for common entities (users, auth)
2. ✅ Use module datasources for domain-specific data
3. ✅ Prefer API calls over direct DB access for loose coupling
4. ✅ Handle missing modules gracefully (try/except)

### **Database**
1. ✅ Always use migrations for schema changes
2. ✅ Keep transactions within single modules when possible
3. ✅ Use async sessions for better performance
4. ✅ Close connections properly

### **Jobs**
1. ✅ Make jobs idempotent (can be retried safely)
2. ✅ Use MonitoredJob for automatic metrics
3. ✅ Handle errors gracefully with retries
4. ✅ Keep jobs focused and composable

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **FastAPI** - Modern, fast web framework
- **Celery** - Distributed task queue
- **SQLAlchemy** - Python SQL toolkit
- **Alembic** - Database migration tool
- **Typer** - CLI framework
- **Prometheus** - Monitoring system
- **Grafana** - Analytics platform

---

## 📞 Support

- **Documentation**: Check the `/docs` folder
- **Issues**: [GitHub Issues](https://github.com/yourusername/phoenix-framework/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/phoenix-framework/discussions)

---

**Built with ❤️ for modular, scalable job processing**

**Phoenix Framework** - Rise from the ashes of monolithic job systems! 🔥
