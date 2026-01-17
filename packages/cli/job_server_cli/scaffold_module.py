"""Module scaffolding functionality for Phoenix Framework"""

import os
from pathlib import Path


def scaffold_module(
    name: str,
    include_cli: bool = False,
    include_api: bool = True,
    include_migrations: bool = True
):
    """
    Scaffold a new Phoenix module
    
    Args:
        name: Module name (e.g., 'analytics')
        include_cli: Include CLI commands
        include_api: Include API routes
        include_migrations: Include database migrations
    """
    module_name = name.replace('-', '_')
    module_path = Path("modules") / name
    
    # Create module directory structure
    os.makedirs(module_path / module_name)
    
    # Create __init__.py with auto-registration
    with open(module_path / module_name / "__init__.py", "w") as f:
        f.write(f'''from pathlib import Path
from job_server_core.module_registry import auto_register_module

__version__ = "0.1.0"

# Auto-register this module with the framework
auto_register_module("{module_name}", Path(__file__).parent.parent)
''')
    
    # Dependencies
    deps = ["job-server-core"]
    if include_migrations:
        deps.append("alembic")
    
    # Create pyproject.toml
    with open(module_path / "pyproject.toml", "w") as f:
        f.write(f'''[project]
name = "{name}"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = {deps}

''')
        
        # CLI entry point
        if include_cli:
            f.write(f'''[project.scripts]
{name} = "{module_name}.cli:main"

''')
        
        # Jobs entry point (always included)
        f.write(f'''[project.entry-points."job_server.jobs"]
{name} = "{module_name}.jobs"

''')
        
        # API entry point
        if include_api:
            f.write(f'''[project.entry-points."job_server.api"]
{name} = "{module_name}.api"

''')
        
        f.write('''[build-system]
requires = ["setuptools>=64", "wheel"]
build-backend = "setuptools.build_meta"

''')
        f.write(f'''[tool.setuptools.packages.find]
where = ["."]
include = ["{module_name}*"]
''')

    # Create settings.toml
    with open(module_path / "settings.toml", "w") as f:
        f.write(f'''# {name} Module Configuration

[datasources.main_db]
    provider = "pgsql"
    url = "postgresql+asyncpg://phoenix:phoenix_password@localhost/{module_name}_db"
    database = "{module_name}_db"

[custom]
    # Add your custom settings here
    api_key = "change_me"
    debug = true
''')
    
    # Create jobs.py (always included)
    with open(module_path / module_name / "jobs.py", "w") as f:
        f.write(f'''"""Jobs for {name} module"""

from job_server_core.jobs.monitored_job import MonitoredJob
from job_server_core.celery_app import celery_app
from job_server_core.framework import module_registry


@celery_app.task(bind=True, base=MonitoredJob, name="{module_name}.hello")
async def hello_job(self, name: str = "World"):
    """
    Example job for {name} module.
    
    This demonstrates:
    - Basic job structure
    - Async support
    - Monitored job (with metrics)
    """
    return {{"message": f"Hello, {{name}} from {name}!"}}


@celery_app.task(bind=True, base=MonitoredJob, name="{module_name}.example_cross_module")
async def example_cross_module_job(self):
    """
    Example: Accessing other modules' datasources and settings.
    
    Uncomment and modify as needed:
    """
    # Access own module's datasource
    # own_db = await module_registry.get_module_session("{module_name}", "main_db")
    
    # Access another module's datasource
    # other_db = await module_registry.get_module_session("other_module", "main_db")
    
    # Access another module's settings
    # api_key = module_registry.get_module_setting("other_module", "api_key")
    
    return {{"status": "example"}}
''')
    
    # Create models.py if migrations enabled
    if include_migrations:
        with open(module_path / module_name / "models.py", "w") as f:
            f.write(f'''"""Database models for {name} module"""

from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from datetime import datetime


class Base(DeclarativeBase):
    """Base class for all {name} models"""
    pass


# Example model - modify or delete as needed
class ExampleModel(Base):
    __tablename__ = "examples"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
''')
    
    # Create CLI if enabled
    if include_cli:
        with open(module_path / module_name / "cli.py", "w") as f:
            f.write(f'''"""CLI commands for {name} module"""

import typer
from job_server_core.module_registry import module_registry

app = typer.Typer(name="{name}")


@app.command()
def hello(name: str = "World"):
    """Say hello"""
    print(f"Hello, {{name}} from {name} CLI!")


@app.command()
def info():
    """Show module information"""
    datasources = module_registry.list_module_datasources("{module_name}")
    config = module_registry.get_module_config("{module_name}")
    
    print(f"Module: {name}")
    print(f"Datasources: {{datasources}}")
    print(f"Custom settings: {{config.get('custom', {{}})}}")


def main():
    app()


if __name__ == "__main__":
    main()
''')
    
    # Create API if enabled
    if include_api:
        with open(module_path / module_name / "api.py", "w") as f:
            f.write(f'''"""API routes for {name} module"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from job_server_core.framework import module_registry

router = APIRouter(prefix="/{module_name}", tags=["{name}"])


class JobRequest(BaseModel):
    name: str = "World"


@router.get("/")
def module_info():
    """Get module information"""
    try:
        datasources = module_registry.list_module_datasources("{module_name}")
        config = module_registry.get_module_config("{module_name}")
        
        return {{
            "module": "{name}",
            "version": "0.1.0",
            "datasources": datasources,
            "has_datasources": len(datasources) > 0
        }}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/jobs/hello")
async def trigger_hello_job(request: JobRequest):
    """Trigger the hello job"""
    from {module_name}.jobs import hello_job
    
    result = hello_job.delay(name=request.name)
    return {{
        "task_id": result.id,
        "status": "submitted"
    }}
''')
    
    # Create README.md
    readme = f'''# {name}

Phoenix Framework module for {name}.

## Features

- ✓ Jobs (background tasks)
'''
    if include_api:
        readme += "- ✓ API endpoints\n"
    if include_cli:
        readme += "- ✓ CLI commands\n"
    if include_migrations:
        readme += "- ✓ Database migrations\n"
    
    readme += f'''- ✓ Auto-registration with Phoenix Framework
- ✓ Cross-module communication support

## Installation

```bash
cd modules/{name}
uv pip install -e .
cd ../..
```

## Configuration

Edit `settings.toml` to configure:
- Database connections (datasources)
- Custom settings (API keys, feature flags, etc.)

## Jobs

This module includes the following background jobs:

- `{module_name}.hello` - Example hello job
- `{module_name}.example_cross_module` - Example cross-module access

### Trigger via Python:

```python
from {module_name}.jobs import hello_job

result = hello_job.delay(name="Phoenix")
print(result.get(timeout=10))
```

### Trigger via API:

```bash
curl -X POST http://localhost:8000/jobs/trigger \\
  -H "Content-Type: application/json" \\
  -d '{{
    "task_name": "{module_name}.hello",
    "kwargs": {{"name": "Phoenix"}}
  }}'
```

'''

    if include_api:
        readme += f'''## API Endpoints

- `GET /{module_name}/` - Module information
- `POST /{module_name}/jobs/hello` - Trigger hello job

View interactive docs at: http://localhost:8000/docs

'''

    if include_cli:
        readme += f'''## CLI Commands

```bash
# Say hello
{name} hello

# Show module info
{name} info
```

'''

    if include_migrations:
        readme += f'''## Database Migrations

### Create Migration

```bash
job-server migrate {name} --message "initial schema" --auto
```

### Apply Migrations

```bash
job-server migrate-up {name}
```

### Rollback Migration

```bash
job-server migrate-down {name}
```

## Models

Define your SQLAlchemy models in `{module_name}/models.py`.

'''

    readme += f'''## Cross-Module Communication

This module can access other modules' datasources and settings:

```python
from job_server_core.framework import module_registry

# Access another module's database
other_db = await module_registry.get_module_session("other_module", "main_db")

# Access another module's settings
api_key = module_registry.get_module_setting("other_module", "api_key")
```

See `docs/CROSS_MODULE_COMMUNICATION.md` for more details.

## Development

### Run Tests

```bash
pytest tests/
```

### Start Worker

```bash
job-server worker
```

### Start API

```bash
job-server api
```

## Next Steps

1. Edit `settings.toml` with your database configuration
2. Define models in `{module_name}/models.py`{' (if using migrations)' if include_migrations else ''}
3. Create your jobs in `{module_name}/jobs.py`
4. {'Add API routes in `' + module_name + '/api.py`' if include_api else ''}
5. {'Add CLI commands in `' + module_name + '/cli.py`' if include_cli else ''}
'''

    with open(module_path / "README.md", "w") as f:
        f.write(readme)
    
    # Create .gitignore
    with open(module_path / ".gitignore", "w") as f:
        f.write('''# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
*.egg-info/
dist/
build/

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

# OS
.DS_Store
Thumbs.db

# Migration versions (comment out if you want to track these)
# migrations/versions/*.py

# Local settings (if you create one)
settings.local.toml
''')
    
    # Create migrations directory if enabled
    if include_migrations:
        migrations_dir = module_path / "migrations"
        os.makedirs(migrations_dir)
        
        # Create alembic.ini
        with open(module_path / "alembic.ini", "w") as f:
            f.write('''[alembic]
script_location = migrations
prepend_sys_path = .
version_path_separator = os
sqlalchemy.url = driver://user:pass@localhost/dbname

[post_write_hooks]

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
''')
        
        # Create migrations/env.py
        with open(migrations_dir / "env.py", "w") as f:
            f.write(f'''from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
import os
import sys
from pathlib import Path

# Add module to path
module_path = Path(__file__).parent.parent
sys.path.insert(0, str(module_path))

# Import models
from {module_name}.models import Base

# Alembic Config object
config = context.config

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set target metadata
target_metadata = Base.metadata

def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={{"paramstyle": "named"}},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {{}}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
''')
        
        # Create migrations/script.py.mako
        with open(migrations_dir / "script.py.mako", "w") as f:
            f.write('''"""${message}

Revision ID: ${up_revision}
Revises: ${down_revision | comma,n}
Create Date: ${create_date}

"""
from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# revision identifiers, used by Alembic.
revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}

def upgrade() -> None:
    ${upgrades if upgrades else "pass"}

def downgrade() -> None:
    ${downgrades if downgrades else "pass"}
''')
        
        # Create versions directory
        os.makedirs(migrations_dir / "versions")
    
    # Print success message
    print(f"\n✅ Module '{name}' created successfully!\n")
    print("📋 Summary:")
    print(f"  • Location: modules/{name}/")
    print(f"  • Jobs: ✓ (always included)")
    print(f"  • CLI: {'✓' if include_cli else '✗'}")
    print(f"  • API: {'✓' if include_api else '✗'}")
    print(f"  • Migrations: {'✓' if include_migrations else '✗'}")
    print(f"  • Auto-registration: ✓")
    
    print("\n📦 Next steps:\n")
    print(f"  1. Install the module:")
    print(f"     cd modules/{name} && uv pip install -e . && cd ../..\n")
    
    if include_migrations:
        print(f"  2. Create initial migration:")
        print(f"     job-server migrate {name} --message 'initial schema' --auto\n")
        print(f"  3. Apply migrations:")
        print(f"     job-server migrate-up {name}\n")
    
    print(f"  {'4' if include_migrations else '2'}. Start services:")
    print(f"     job-server worker  # Terminal 1")
    print(f"     job-server api     # Terminal 2\n")
    
    if include_api:
        print(f"  {'5' if include_migrations else '3'}. Test the API:")
        print(f"     curl http://localhost:8000/{module_name}/\n")
    
    print(f"  Check the README.md for more details: modules/{name}/README.md\n")
