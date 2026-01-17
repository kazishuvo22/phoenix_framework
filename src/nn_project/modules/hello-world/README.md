# hello-world

Phoenix Framework module for hello-world.

## Features

- ✓ Jobs (background tasks)
- ✓ API endpoints
- ✓ CLI commands
- ✓ Auto-registration with Phoenix Framework
- ✓ Cross-module communication support

## Installation

```bash
cd modules/hello-world
uv pip install -e .
cd ../..
```

## Configuration

Edit `settings.toml` to configure:
- Database connections (datasources)
- Custom settings (API keys, feature flags, etc.)

## Jobs

This module includes the following background jobs:

- `hello_world.hello` - Example hello job
- `hello_world.example_cross_module` - Example cross-module access

### Trigger via Python:

```python
from hello_world.jobs import hello_job

result = hello_job.delay(name="Phoenix")
print(result.get(timeout=10))
```

### Trigger via API:

```bash
curl -X POST http://localhost:8000/jobs/trigger \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "hello_world.hello",
    "kwargs": {"name": "Phoenix"}
  }'
```

## API Endpoints

- `GET /hello_world/` - Module information
- `POST /hello_world/jobs/hello` - Trigger hello job

View interactive docs at: http://localhost:8000/docs

## CLI Commands

```bash
# Say hello
hello-world hello

# Show module info
hello-world info
```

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
2. Define models in `hello_world/models.py`
3. Create your jobs in `hello_world/jobs.py`
4. Add API routes in `hello_world/api.py`
5. Add CLI commands in `hello_world/cli.py`
