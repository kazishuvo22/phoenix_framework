PHOENIX FRAMEWORK - PROJECT STRUCTURE
=====================================

```
phoenix-framework/
│
├── 📦 CORE FRAMEWORK PACKAGES
│   ├── packages/
│   │   ├── core/                               Framework core library
│   │   │   ├── job_server_core/
│   │   │   │   ├── jobs/                       Job system
│   │   │   │   │   ├── base_job.py             ├─ Async job base class
│   │   │   │   │   └── monitored_job.py        └─ Job with Prometheus metrics
│   │   │   │   │
│   │   │   │   ├── datasources/               Data access layer
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   └── manager.py             ├─ Multi-DB connection manager
│   │   │   │   │
│   │   │   │   ├── migrations/                Migration system
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   └── manager.py             ├─ Alembic migration manager
│   │   │   │   │
│   │   │   │   ├── testing/                   Test utilities
│   │   │   │   │   ├── __init__.py
│   │   │   │   │   └── harness.py             ├─ In-process job testing
│   │   │   │   │
│   │   │   │   ├── config.py                  TOML configuration system
│   │   │   │   ├── celery_app.py              Celery setup & discovery
│   │   │   │   ├── worker.py                  Worker process
│   │   │   │   ├── scheduler.py               Job scheduling
│   │   │   │   ├── framework.py               Main exports (datasource_manager)
│   │   │   │   └── module_registry.py         Cross-module registry
│   │   │   │
│   │   │   ├── tests/                         Core tests
│   │   │   │   ├── test_config.py
│   │   │   │   └── test_harness.py
│   │   │   │
│   │   │   └── pyproject.toml                 Core package definition
│   │   │
│   │   ├── api/                               REST API package
│   │   │   ├── job_server_api/
│   │   │   │   └── main.py                    🌐 FastAPI app + auto-discovery
│   │   │   │                                     ├─ Job management endpoints
│   │   │   │                                     ├─ Module registry endpoints
│   │   │   │                                     └─ Metrics endpoints
│   │   │   ├── tests/
│   │   │   │   └── test_endpoints.py
│   │   │   └── pyproject.toml
│   │   │
│   │   └── cli/                               CLI tools package
│   │       ├── job_server_cli/
│   │       │   ├── main.py                    💻 CLI commands
│   │       │   │                                 ├─ worker, api, beat
│   │       │   │                                 ├─ migrate commands
│   │       │   │                                 └─ new-module
│   │       │   └── migrations.py              Migration CLI logic
│   │       ├── tests/
│   │       │   └── test_commands.py
│   │       └── pyproject.toml
│
├── 🔌 PLUGGABLE MODULES
│   ├── modules/
│   │   ├── my-module_1/                         Example module #1
│   │   │   ├── my_module_1/
│   │   │   │   ├── __init__.py                     Auto-registration code
│   │   │   │   ├── jobs.py                         Background jobs
│   │   │   │   ├── api.py                          FastAPI routes
│   │   │   │   ├── cli.py                          CLI commands
│   │   │   │   └── models.py                       SQLAlchemy models
│   │   │   │
│   │   │   ├── migrations/                     Alembic migrations
│   │   │   │   ├── versions/
│   │   │   │   │   └── a796684f2021_*.py           Migration file
│   │   │   │   ├── env.py                          Migration environment
│   │   │   │   └── script.py.mako                  Migration template
│   │   │   │
│   │   │   ├── settings.toml                   Module configuration
│   │   │   ├── alembic.ini                     Alembic config
│   │   │   ├── pyproject.toml                  Package definition
│   │   │   └── README.md                       Module documentation
│   │   │
│   │   └── my-module-2/                        Example module #2
│   │       ├── my_module_2/
│   │       │   ├── __init__.py                     Auto-registration
│   │       │   ├── jobs.py                         Jobs (mandatory)
│   │       │   ├── api.py                          API routes
│   │       │   ├── cli.py                          CLI commands
│   │       │   ├── models.py                       Models
│   │       │   └── cross_module_example.py         Cross-module examples (NEW)
│   │       │
│   │       ├── migrations/
│   │       ├── settings.toml                    Config (with datasources)
│   │       ├── alembic.ini
│   │       ├── pyproject.toml
│   │       └── README.md
│
│
├── 📊 MONITORING
│   ├── grafana/
│   │   └── provisioning/
│   │       ├── dashboards/
│   │       │   ├── dashboard.yml
│   │       │   └── phoenix-metrics.json    Grafana dashboard
│   │       └── datasources/
│   │           └── prometheus.yml          Prometheus datasource
│   │
│   └── prometheus.yml                      Prometheus config
│
├── CONFIGURATION
│   ├── settings.toml                        ⭐ Root framework config (NEW)
│   │                                           ├─ Shared datasources
│   │                                           ├─ API settings
│   │                                           ├─ Celery settings
│   │                                           └─ Custom settings
│   │
│   ├── settings.production.toml             Production config
│   ├── pyproject.toml                       Workspace config (uv)

```

CORE FILES
-------------

```
├─ packages/core/job_server_core/config.py                  TOML configuration loader
├─ packages/core/job_server_core/framework.py               Main framework exports
├─ packages/core/job_server_core/celery_app.py              Celery + auto-discovery
├─ packages/core/job_server_core/datasources/manager.py     DB connection manager
├─ packages/core/job_server_core/jobs/monitored_job.py      Metrics-enabled jobs
├─ packages/api/job_server_api/main.py                      FastAPI with auto-discovery
└─ packages/cli/job_server_cli/main.py                      CLI
```

MODULE TEMPLATE FILES
------------------------

```
├─ modules/*/settings.toml                   Module-specific configuration
├─ modules/*/pyproject.toml                  Entry points (jobs, api, cli)
├─ modules/*/*/__init__.py                   Auto-registration
├─ modules/*/*/jobs.py                       Background jobs (always present)
├─ modules/*/*/api.py                        FastAPI routes (optional)
├─ modules/*/*/cli.py                        CLI commands (optional)
├─ modules/*/*/models.py                     SQLAlchemy models (with migrations)
└─ modules/*/migrations/                     Alembic migrations (optional)
```

ENTRY POINTS SYSTEM
===================

```
pyproject.toml declares entry points for auto-discovery:

[project.entry-points."job_server.jobs"]      # Jobs (always required)
my-module = "my_module.jobs"

[project.entry-points."job_server.api"]       # API routes (optional)
my-module = "my_module.api"

[project.scripts]                             # CLI commands (optional)
my-module = "my_module.cli:main"
```

When worker/API starts:

1. Scans installed packages for entry points
2. Imports modules (triggers auto-registration)
3. Loads jobs/routes automatically
4. No central configuration needed

CONFIGURATION HIERARCHY
=======================

```
1. ROOT SETTINGS (settings.toml)
   ├─ Shared datasources (all modules can access)
   ├─ Framework settings (API, Celery)
   └─ Custom settings (environment, logging)

2. MODULE SETTINGS (modules/*/settings.toml)
   ├─ Module-specific datasources
   └─ Module custom settings

3. ENVIRONMENT VARIABLES
   └─ JOB_SERVER_CONFIG=path/to/settings.toml
```

DATA ACCESS PATTERNS
====================

1. SHARED DATASOURCES (Framework Level)

```
   from job_server_core.framework import datasource_manager
   session = await datasource_manager.get_session("shared_db")
```

2. OWN MODULE DATASOURCES

```
   from job_server_core.module_registry import module_registry
   session = await module_registry.get_module_session("my_module", "main_db")
```

3. CROSS-MODULE ACCESS

```
   from job_server_core.module_registry import module_registry
   session = await module_registry.get_module_session("other_module", "main_db")
   setting = module_registry.get_module_setting("other_module", "api_key")
```

WORKFLOW EXAMPLE
================

```
1. CREATE MODULE
   └─ job-server new-module analytics --api --migrations

2. MODULE AUTO-REGISTERS
   └─ On import, calls auto_register_module()

3. MODULE REGISTRY LOADS
   └─ Reads settings.toml
   └─ Creates DataSourceManager for module
   └─ Stores in global registry

4. CROSS-MODULE ACCESS
   └─ Any module can access via module_registry
   └─ Get datasource sessions
   └─ Get configuration settings

5. JOBS EXECUTE
   └─ Can access own DB
   └─ Can access other module DBs
   └─ Can access shared DBs
```

API ENDPOINTS MAP
=================

```
Core Framework:
├─ GET  /                          API info
├─ GET  /health                    Health check
├─ GET  /config                    Show configuration
├─ GET  /tasks                     List registered tasks
├─ POST /jobs/trigger              Trigger a job
├─ GET  /jobs/{id}/status          Job status
├─ GET  /jobs/{id}/result          Job result (blocking)
├─ DELETE /jobs/{id}               Cancel job
├─ GET  /workers                   Worker stats
├─ GET  /modules                   List job modules
├─ GET  /metrics                   Prometheus metrics
└─ GET  /job-metrics               Job-specific metrics
```

```
Module Registry:
├─ GET  /registry/modules          List all registered modules
└─ GET  /registry/datasources      Show all datasources
```

```
Module-Specific (auto-discovered):
└─ GET  /{module_name}/*           Module routes from api.py
```

CLI COMMANDS MAP
================

Server:

```
├─ job-server worker               Start Celery worker
├─ job-server beat                 Start scheduler
├─ job-server api                  Start FastAPI server
└─ job-server show-config          Display configuration
```

Migrations:

```
├─ job-server migrate <module> --message "msg" --auto
├─ job-server migrate-up <module>
└─ job-server migrate-down <module>
```

Module Management:

```
└─ job-server new-module <name> [--cli] [--api] [--migrations]
   ├─ Jobs: Always included (mandatory)
   ├─ CLI: Optional (--cli / --no-cli)
   ├─ API: Optional (--api / --no-api, default: yes)
   └─ Migrations: Optional (--migrations / --no-migrations, default: yes)
```

MONITORING STACK
================

Prometheus (metrics):

```
├─ Scrapes /metrics endpoint
├─ Job execution counts
├─ Job duration histograms
├─ Job error rates
└─ Consecutive failure tracking
```

Grafana (visualization):

```
├─ Phoenix metrics dashboard
├─ Job performance graphs
├─ Worker statistics
└─ Error rate trends
```

Access:

```
├─ Prometheus: http://localhost:9090
├─ Grafana: http://localhost:3000
└─ Metrics endpoint: http://localhost:8000/metrics
```

DOCKER SERVICES
===============

docker-compose.yml includes:

```
├─ redis                           Message broker (port 6379)
├─ postgres                        Database (port 5432)
├─ worker                          Celery worker
├─ api                             FastAPI server (port 8000)
├─ prometheus                      Metrics collector (port 9090)
└─ grafana                         Dashboards (port 3000)
```

Commands:

```
├─ docker-compose up -d            Start all services
├─ docker-compose logs -f          View logs
├─ docker-compose down             Stop all services
└─ docker-compose ps               Service status
```

TESTING STRUCTURE
=================

```
tests/
├─ test_cross_module.py            ⭐ Cross-module tests
│  ├─ test_module_registration
│  ├─ test_cross_module_datasource_access
│  ├─ test_module_settings_access
│  └─ test_auto_registration
│
├─ test_api_usage.py               API integration tests
├─ integration/
│  └─ test_full_workflow.py        End-to-end workflow tests
│
packages/core/tests/
├─ test_config.py                  Configuration tests
└─ test_harness.py                 Job testing harness tests

packages/api/tests/
└─ test_endpoints.py               API endpoint tests

packages/cli/tests/
└─ test_commands.py                CLI command tests

Run tests:
├─ pytest tests/ -v                All tests
├─ pytest tests/test_cross_module.py -v
└─ pytest --cov=job_server_core --cov-report=html
```

DEPLOYMENT OPTIONS
==================

```
1. LOCAL DEVELOPMENT
   ├─ job-server worker            Terminal 1
   └─ job-server api               Terminal 2
```

```
2. DOCKER COMPOSE (Full Stack)
   └─ docker-compose up -d
```

```
3. DOCKER MULTI-STAGE (Production)
   ├─ docker build --target worker -t phoenix-worker .
   ├─ docker build --target api -t phoenix-api .
   ├─ docker run -d phoenix-worker
   └─ docker run -d -p 8000:8000 phoenix-api
```

SUMMARY
=======

```
📦 PACKAGES:        3 (core, api, cli)
🔌 MODULES:         2 (my-module-1, my-module-2) [extensible]
📄 CONFIG FILES:    settings.toml (root) + per-module settings.toml
🗄️  DATABASES:      Per-module + shared datasources
🔗 COMMUNICATION:   Three-tier (shared, module, cross-module)
📊 MONITORING:      Prometheus + Grafana
🧪 TESTING:         pytest + pytest-asyncio
🐳 DEPLOYMENT:      Docker + Docker Compose
💻 CLI:             Typer-based commands
🌐 API:             FastAPI with auto-discovery
🛠️ JOBS:            Celery with async support (always mandatory)
```