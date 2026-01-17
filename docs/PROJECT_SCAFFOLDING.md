# 🚀 Phoenix Framework Project Scaffolding

## Overview

Phoenix Framework now supports creating complete project scaffolds with a single command. This guide explains how to create projects and modules within them.

---

## 🆕 New Commands

### 1. `job-server new-project` - Create a New Project

Creates a complete Phoenix Framework project with all necessary files and structure.

### 2. `job-server new-module` - Create a Module (Enhanced)

Now intelligently detects projects and creates modules in the right location.

---

## 📦 Creating a New Project

### Interactive Mode (Recommended)

```bash
job-server new-project my-awesome-project
```

**You'll be prompted for:**
- ✓ Include Dockerfile? [Y/n]
- ✓ Include docker-compose.yml? [Y/n]
- ✓ Include a sample module? [Y/n]

### Non-Interactive Mode

```bash
# Full-featured project
job-server new-project my-project --docker --docker-compose --sample-module --no-interactive

# Minimal project (no Docker)
job-server new-project my-project --no-docker --no-docker-compose --no-sample-module --no-interactive
```

---

## 📁 Project Structure Created

```
my-project/
├── modules/                    # Modules directory
│   └── hello-world/           # Sample module (optional)
├── tests/                     # Integration tests
├── docs/                      # Documentation
├── settings.toml              # Framework configuration
├── pyproject.toml             # Project metadata
├── Makefile                   # Common tasks
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
├── README.md                  # Project documentation
├── Dockerfile                 # Multi-stage Docker build (optional)
├── .dockerignore              # Docker ignore rules (optional)
└── docker-compose.yml         # Full stack setup (optional)
```

---

## 🗂️ File Details

### `pyproject.toml`
- Project metadata
- Dependencies (job-server-core, api, cli)
- Test dependencies (pytest, coverage)
- Workspace configuration for modules

### `settings.toml`
- API settings (host, port)
- Celery broker configuration
- Shared datasources section
- Custom application settings

### `Makefile`
Common development tasks:
- `make setup` - Install uv and create venv
- `make install` - Install all packages
- `make worker` - Start Celery worker
- `make api` - Start FastAPI server
- `make test` - Run tests
- `make new-module` - Create new module
- `make dev` - Start development services
- `make clean` - Clean temporary files

### `.env.example`
Environment variables template:
- Redis configuration
- PostgreSQL configuration  
- API settings
- Celery settings
- Application settings

### `Dockerfile` (Optional)
Multi-stage build with targets:
- `builder` - Builds and installs dependencies
- `worker` - Celery worker image
- `api` - FastAPI API image

### `docker-compose.yml` (Optional)
Complete stack:
- Redis (message broker)
- PostgreSQL (database)
- Worker (Celery worker)
- API (FastAPI server)

### `README.md`
Complete project documentation with:
- Quick start guide
- Project structure
- Development commands
- Docker usage
- API endpoints
- Monitoring

---

## 🔧 Creating Modules in Projects

### Automatic Project Detection

When you run `job-server new-module`, the CLI automatically:

1. **Detects Phoenix projects** in your workspace
2. **Asks which project** to use (if multiple found)
3. **Creates module** in the selected project's `modules/` directory

### Scenarios

#### Scenario 1: Single Project

```bash
# In project root
cd my-project
job-server new-module analytics

# Module created in: my-project/modules/analytics/
```

#### Scenario 2: Multiple Projects

```bash
# Workspace with multiple projects
├── src/
│   ├── project-a/
│   └── project-b/

# Run from workspace root
job-server new-module analytics

# You'll be asked to select:
# 📁 Multiple Phoenix projects detected:
#   1. project-a (src/project-a)
#   2. project-b (src/project-b)
#   0. Create in current directory (no project)
# Select project (number): 1

# Module created in: src/project-a/modules/analytics/
```

#### Scenario 3: Specify Project via Flag

```bash
# Create in specific project
job-server new-module analytics --project my-project

# Module created in: my-project/modules/analytics/
```

#### Scenario 4: No Project (Standalone Module)

```bash
# If no project detected, you'll be asked:
# ⚠️  No Phoenix project detected. Create module in current directory? [Y/n]

# Module created in: modules/analytics/
```

---

## 🎯 Complete Workflow Example

### 1. Create Project

```bash
job-server new-project my-saas-platform
```

**Output:**
```
✅ Project 'my-saas-platform' created successfully!

📋 What was created:
  • Project structure in: my-saas-platform/
  • Configuration: settings.toml
  • Build file: Makefile
  • Package file: pyproject.toml
  • Environment: .env.example
  • Git ignore: .gitignore
  • Docker: Dockerfile & .dockerignore
  • Docker Compose: docker-compose.yml
  • Sample module: modules/hello-world/

📦 Next steps:

  1. Enter project directory:
     cd my-saas-platform

  2. Setup environment:
     make setup
     source .venv/bin/activate

  3. Install packages:
     make install

  4. Start services with Docker:
     docker-compose up -d

  5. Start worker and API:
     make worker  # Terminal 1
     make api     # Terminal 2

  6. Test the sample module:
     curl http://localhost:8000/hello_world/

  7. Create your own module:
     make new-module name=my-module
```

### 2. Setup Project

```bash
cd my-saas-platform
make setup
source .venv/bin/activate
make install
```

### 3. Start Services

```bash
# Option A: Docker Compose
docker-compose up -d

# Option B: Manual
docker run -d -p 6379:6379 redis:alpine
```

### 4. Run Worker and API

```bash
# Terminal 1
make worker

# Terminal 2  
make api
```

### 5. Create Modules

```bash
# Create user management module
job-server new-module user-management --api --migrations

# Create analytics module
job-server new-module analytics --api --cli --migrations

# Create email service
job-server new-module email-service --no-api --no-cli
```

### 6. Project Structure After Modules

```
my-saas-platform/
├── modules/
│   ├── hello-world/           # Sample
│   ├── user-management/       # Your modules
│   ├── analytics/
│   └── email-service/
├── tests/
├── docs/
├── settings.toml
├── Makefile
└── ...
```

---

## 🐳 Docker Usage

### Development with Docker Compose

```bash
# Start all services (Redis, PostgreSQL, Worker, API)
docker-compose up -d

# View logs
docker-compose logs -f worker
docker-compose logs -f api

# Stop services
docker-compose down

# Rebuild after changes
docker-compose up -d --build
```

### Production Deployment

```bash
# Build images
docker build --target worker -t my-project-worker .
docker build --target api -t my-project-api .

# Run worker
docker run -d \
  --name my-worker \
  -e CELERY_BROKER_URL=redis://redis:6379/0 \
  my-project-worker

# Run API
docker run -d \
  --name my-api \
  -p 8000:8000 \
  -e CELERY_BROKER_URL=redis://redis:6379/0 \
  my-project-api
```

---

## 🔄 Multi-Project Workspace

### Structure

```
workspace/
├── src/
│   ├── user-service/          # Project 1
│   │   ├── modules/
│   │   ├── settings.toml
│   │   └── pyproject.toml
│   │
│   ├── payment-service/       # Project 2
│   │   ├── modules/
│   │   ├── settings.toml
│   │   └── pyproject.toml
│   │
│   └── analytics-service/     # Project 3
│       ├── modules/
│       ├── settings.toml
│       └── pyproject.toml
│
└── shared-packages/           # Shared libraries
```

### Working with Multiple Projects

```bash
# From workspace root
cd workspace

# Create module - will ask which project
job-server new-module order-processing

# Or specify project
job-server new-module order-processing --project user-service

# Module created in: src/user-service/modules/order-processing/
```

---

## ⚙️ Configuration

### Shared Datasources

Edit `settings.toml` to add shared datasources:

```toml
[job_server.datasources]
  # Shared by all modules in this project
  [job_server.datasources.shared_users_db]
  provider = "pgsql"
  url = "postgresql+asyncpg://phoenix:phoenix_password@localhost/users_db"
  database = "users_db"
```

### Module-Specific Datasources

Each module has its own `settings.toml`:

```toml
# modules/analytics/settings.toml
[datasources.analytics_db]
  provider = "pgsql"
  url = "postgresql+asyncpg://phoenix:phoenix_password@localhost/analytics_db"
  database = "analytics_db"
```

### Environment Variables

Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
# Edit .env with your values
```

---

## 🧪 Testing

### Project-Level Tests

```bash
# Run all tests
make test

# With coverage
make test-coverage

# Specific module tests
pytest modules/analytics/tests/
```

### Test Structure

```
my-project/
├── tests/                     # Integration tests
│   ├── test_api_usage.py
│   └── integration/
│       └── test_full_workflow.py
└── modules/
    └── analytics/
        └── tests/             # Module-specific tests
            └── test_jobs.py
```

---

## 📊 Monitoring

All projects include built-in monitoring:

- **Health**: http://localhost:8000/health
- **Metrics**: http://localhost:8000/metrics
- **Job Metrics**: http://localhost:8000/job-metrics
- **Module Registry**: http://localhost:8000/registry/modules
- **API Docs**: http://localhost:8000/docs

---

## 💡 Best Practices

### 1. **One Project per Service**
```bash
# Good: Separate projects for separate services
user-service/
payment-service/
analytics-service/

# Not recommended: One project with all modules
```

### 2. **Use Docker Compose for Development**
- Simplifies local development
- Ensures consistency across team
- Easy to spin up/down

### 3. **Module Naming**
- Use descriptive names: `user-management`, `email-service`
- Hyphens in names (converted to underscores in Python)
- Lowercase

### 4. **Shared vs Module Datasources**
- **Shared** for common data (users, auth, logs)
- **Module-specific** for domain data

### 5. **Version Control**
```bash
# Initialize git in project
cd my-project
git init
git add .
git commit -m "Initial commit: Phoenix Framework project"
```

---

## 🔧 Troubleshooting

### Module Not Detected

**Problem:** Created module not showing in registry

**Solution:**
```bash
# Ensure module is installed
cd modules/my-module
uv pip install -e .
cd ../..

# Restart worker
make worker
```

### Multiple Projects Confusion

**Problem:** CLI creates module in wrong project

**Solution:**
```bash
# Always specify project explicitly
job-server new-module my-module --project target-project

# Or run from within project directory
cd target-project
job-server new-module my-module
```

### Docker Build Issues

**Problem:** Docker build fails

**Solution:**
```bash
# Ensure all modules are installed locally first
make install

# Clean Docker cache
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

---

## 📚 Additional Resources

- **Cross-Module Communication**: `docs/CROSS_MODULE_COMMUNICATION.md`
- **Module Creation**: `docs/NEW_MODULE_COMMAND.md`
- **Quick Reference**: `docs/QUICK_REFERENCE_CROSS_MODULE.md`
- **Project README**: `README.md` (in each project)

---

## 🎉 Summary

### Project Creation
```bash
job-server new-project my-project
```

Creates a complete Phoenix Framework project with:
- ✅ Project structure
- ✅ Configuration files
- ✅ Makefile for common tasks
- ✅ Docker support (optional)
- ✅ Sample module (optional)
- ✅ Full documentation

### Module Creation
```bash
job-server new-module my-module
```

Intelligently creates modules:
- ✅ Detects existing projects
- ✅ Asks which project to use
- ✅ Creates in correct location
- ✅ Auto-registration included

**You now have everything you need to build scalable, modular Phoenix applications! 🚀**
