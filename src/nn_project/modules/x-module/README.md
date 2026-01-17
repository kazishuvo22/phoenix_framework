# x-module

Phoenix Framework module for x-module.

## Features

- ✓ Jobs (background tasks)
- ✓ CLI commands
- ✓ Auto-registration with Phoenix Framework
- ✓ Cross-module communication support

## Installation

```bash
cd modules/x-module
uv pip install -e .
cd ../..
```

## Configuration

Edit `settings.toml` to configure:
- Database connections (datasources)
- Custom settings (API keys, feature flags, etc.)

## Jobs

This module includes the following background jobs:

- `x_module.hello` - Example hello job
- `x_module.example_cross_module` - Example cross-module access

### Trigger via Python:

```python
from x_module.jobs import hello_job

result = hello_job.delay(name="Phoenix")
print(result.get(timeout=10))
```

### Trigger via API:

```bash
curl -X POST http://localhost:8000/jobs/trigger \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "x_module.hello",
    "kwargs": {"name": "Phoenix"}
  }'
```

## CLI Commands

```bash
# Say hello
x-module hello

# Show module info
x-module info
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
2. Define models in `x_module/models.py`
3. Create your jobs in `x_module/jobs.py`
4. 
5. Add CLI commands in `x_module/cli.py`
