# 🆕 Updated Module Creation Command

## ✅ What Changed

### **Jobs are Now Mandatory**
- Jobs are **always included** in every module (cannot be disabled)
- Removed `--jobs` option
- Every Phoenix module is a job module by default

### **Simplified Options**
- `--cli / --no-cli` - Include CLI commands (default: False)
- `--api / --no-api` - Include API routes (default: True)  
- `--migrations / --no-migrations` - Include database migrations (default: True)

### **Auto-Registration Built-In**
- All new modules automatically register with the module registry
- Cross-module communication ready out of the box
- No manual setup required

### **Better Examples**
- Jobs include cross-module access examples
- CLI commands show module registry usage
- API routes demonstrate module information endpoints

---

## 🚀 Usage Examples

### Interactive Mode (Default)
```bash
job-server new-module analytics

# You'll be prompted for:
# ✓ Jobs: Always included (mandatory)
#   Include CLI commands? [y/N]
#   Include API routes? [Y/n]
#   Include database migrations? [Y/n]
```

### Non-Interactive Mode
```bash
# API + Jobs only (minimal)
job-server new-module analytics --no-cli --no-migrations --no-interactive

# Full-featured module
job-server new-module analytics --cli --api --migrations --no-interactive

# Jobs + Migrations only
job-server new-module analytics --no-cli --no-api --migrations --no-interactive
```

---

## 📋 What Gets Created

### **Always Created** (Every Module)
```
modules/analytics/
├── analytics_module/
│   ├── __init__.py          # ✅ Auto-registration included
│   └── jobs.py              # ✅ Always included (mandatory)
├── settings.toml            # ✅ Module configuration
├── pyproject.toml           # ✅ Package metadata
└── README.md                # ✅ Documentation
```

### **With --api** (Default: Yes)
```
modules/analytics/
├── analytics_module/
│   └── api.py               # FastAPI router
└── ...
```

### **With --cli**
```
modules/analytics/
├── analytics_module/
│   └── cli.py               # Typer CLI app
└── ...
```

### **With --migrations** (Default: Yes)
```
modules/analytics/
├── analytics_module/
│   └── models.py            # SQLAlchemy models
├── migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
└── alembic.ini
```

---

## 🎨 Generated Files

### 1. **`__init__.py`** - Auto-Registration
```python
from pathlib import Path
from job_server_core.module_registry import auto_register_module

__version__ = "0.1.0"

# Auto-register this module with the framework
auto_register_module("analytics_module", Path(__file__).parent.parent)
```

### 2. **`jobs.py`** - Jobs (Always Included)
```python
from job_server_core.jobs.monitored_job import MonitoredJob
from job_server_core.celery_app import celery_app
from job_server_core.framework import module_registry


@celery_app.task(bind=True, base=MonitoredJob, name="analytics_module.hello")
async def hello_job(self, name: str = "World"):
    """Example job"""
    return {"message": f"Hello, {name} from analytics!"}


@celery_app.task(bind=True, base=MonitoredJob, name="analytics_module.example_cross_module")
async def example_cross_module_job(self):
    """Example: Cross-module access"""
    # Access own module's datasource
    # own_db = await module_registry.get_module_session("analytics_module", "main_db")
    
    # Access another module's datasource
    # other_db = await module_registry.get_module_session("other_module", "main_db")
    
    return {"status": "example"}
```

### 3. **`api.py`** - API Routes (If --api)
```python
from fastapi import APIRouter
from job_server_core.framework import module_registry

router = APIRouter(prefix="/analytics_module", tags=["analytics"])


@router.get("/")
def module_info():
    """Get module information"""
    datasources = module_registry.list_module_datasources("analytics_module")
    config = module_registry.get_module_config("analytics_module")
    
    return {
        "module": "analytics",
        "version": "0.1.0",
        "datasources": datasources,
        "has_datasources": len(datasources) > 0
    }


@router.post("/jobs/hello")
async def trigger_hello_job(request: JobRequest):
    """Trigger the hello job"""
    from analytics_module.jobs import hello_job
    
    result = hello_job.delay(name=request.name)
    return {"task_id": result.id, "status": "submitted"}
```

### 4. **`cli.py`** - CLI Commands (If --cli)
```python
import typer
from job_server_core.module_registry import module_registry

app = typer.Typer(name="analytics")


@app.command()
def hello(name: str = "World"):
    """Say hello"""
    print(f"Hello, {name} from analytics CLI!")


@app.command()
def info():
    """Show module information"""
    datasources = module_registry.list_module_datasources("analytics_module")
    config = module_registry.get_module_config("analytics_module")
    
    print(f"Module: analytics")
    print(f"Datasources: {datasources}")
    print(f"Custom settings: {config.get('custom', {})}")
```

### 5. **`settings.toml`** - Configuration
```toml
# analytics Module Configuration

[datasources.main_db]
    provider = "pgsql"
    url = "postgresql+asyncpg://phoenix:phoenix_password@localhost/analytics_module_db"
    database = "analytics_module_db"

[custom]
    # Add your custom settings here
    api_key = "change_me"
    debug = true
```

### 6. **`models.py`** - Database Models (If --migrations)
```python
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime


class Base(DeclarativeBase):
    """Base class for all analytics models"""
    pass


class ExampleModel(Base):
    __tablename__ = "examples"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
```

---

## 📦 Complete Workflow

### 1. Create Module
```bash
job-server new-module analytics --cli --api --migrations
```

**Output:**
```
✅ Module 'analytics' created successfully!

📋 Summary:
  • Location: modules/analytics/
  • Jobs: ✓ (always included)
  • CLI: ✓
  • API: ✓
  • Migrations: ✓
  • Auto-registration: ✓

📦 Next steps:

  1. Install the module:
     cd modules/analytics && uv pip install -e . && cd ../..

  2. Create initial migration:
     job-server migrate analytics --message 'initial schema' --auto

  3. Apply migrations:
     job-server migrate-up analytics

  4. Start services:
     job-server worker  # Terminal 1
     job-server api     # Terminal 2

  5. Test the API:
     curl http://localhost:8000/analytics_module/
```

### 2. Install Module
```bash
cd modules/analytics
uv pip install -e .
cd ../..
```

### 3. Create Migration (If using migrations)
```bash
job-server migrate analytics --message "initial schema" --auto
```

### 4. Apply Migration
```bash
job-server migrate-up analytics
```

### 5. Start Services
```bash
# Terminal 1
job-server worker

# Terminal 2
job-server api
```

### 6. Test Module

**Via API:**
```bash
# Module info
curl http://localhost:8000/analytics_module/

# Trigger job
curl -X POST http://localhost:8000/analytics_module/jobs/hello \
  -H "Content-Type: application/json" \
  -d '{"name": "Phoenix"}'
```

**Via CLI (if --cli):**
```bash
analytics hello Phoenix
analytics info
```

**Via Python:**
```python
from analytics_module.jobs import hello_job

result = hello_job.delay(name="Phoenix")
print(result.get(timeout=10))
```

---

## 🎯 Module Combinations

### Jobs + API (Default)
```bash
job-server new-module my-module --no-interactive
```
✅ Use for: Web-triggered background jobs

### Jobs + API + Migrations
```bash
job-server new-module my-module --migrations --no-interactive
```
✅ Use for: Data processing with persistence

### Jobs + CLI + Migrations
```bash
job-server new-module my-module --cli --no-api --migrations --no-interactive
```
✅ Use for: Command-line tools with database

### Jobs Only (Minimal)
```bash
job-server new-module my-module --no-cli --no-api --no-migrations --no-interactive
```
✅ Use for: Pure background workers

### Full Featured
```bash
job-server new-module my-module --cli --api --migrations --no-interactive
```
✅ Use for: Complete application module

---

## 🔄 Comparison: Old vs New

### **Old Command**
```bash
job-server new-module analytics --jobs --api --cli --migrations
```
- Had to explicitly enable jobs
- Jobs were optional
- No auto-registration

### **New Command**
```bash
job-server new-module analytics --api --cli --migrations
```
- Jobs always included (mandatory)
- Fewer flags needed
- Auto-registration built-in
- Cross-module examples included

---

## 📚 Next Steps After Module Creation

1. **Edit `settings.toml`** - Configure database and custom settings
2. **Define models** in `models.py` (if using migrations)
3. **Create jobs** in `jobs.py` - Add your business logic
4. **Add API routes** in `api.py` (if using API)
5. **Add CLI commands** in `cli.py` (if using CLI)
6. **Write tests** for your module
7. **Deploy** - Module auto-registers when worker/API starts

---

## ✅ Benefits

1. **Jobs Always Included** - Every module is a job module
2. **Auto-Registration** - Works with cross-module system immediately
3. **Better Examples** - Shows cross-module patterns
4. **Cleaner Defaults** - API + Migrations on by default
5. **Rich Output** - Clear next steps after creation
6. **Production Ready** - Includes monitoring, metrics, async support

---

**Your new modules are now ready for cross-module communication! 🚀**
