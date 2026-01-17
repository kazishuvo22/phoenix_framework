# n_module

Phoenix Framework module for n_module.

## Features

- ✓ Jobs (background tasks)
- ✓ API endpoints
- ✓ CLI commands
- ✓ Database migrations
- ✓ Auto-registration with Phoenix Framework
- ✓ Cross-module communication support

## Installation

```bash
cd modules/n_module
uv pip install -e .
cd ../..
```

## Configuration

Edit `settings.toml` to configure:
- Database connections (datasources)
- Custom settings (API keys, feature flags, etc.)

## Jobs

This module includes the following background jobs:

- `n_module.hello` - Example hello job
- `n_module.example_cross_module` - Example cross-module access

### Trigger via Python:

```python
from n_module.jobs import hello_job

result = hello_job.delay(name="Phoenix")
print(result.get(timeout=10))
```

### Trigger via API:

```bash
curl -X POST http://localhost:8000/jobs/trigger \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "n_module.hello",
    "kwargs": {"name": "Phoenix"}
  }'
```

## API Endpoints

- `GET /n_module/` - Module information
- `POST /n_module/jobs/hello` - Trigger hello job

View interactive docs at: http://localhost:8000/docs

## CLI Commands

```bash
# Say hello
n_module hello

# Show module info
n_module info
```

## Database Migrations

### Create Migration

```bash
job-server migrate n_module --message "initial schema" --auto
```

### Apply Migrations

```bash
job-server migrate-up n_module
```

### Rollback Migration

```bash
job-server migrate-down n_module
```

## Models

Define your SQLAlchemy models in `n_module/models.py`.

## Cross-Module Communication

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
2. Define models in `n_module/models.py` (if using migrations)
3. Create your jobs in `n_module/jobs.py`
4. Add API routes in `n_module/api.py`
5. Add CLI commands in `n_module/cli.py`
