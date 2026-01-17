# 📦 Phoenix Framework Installation Guide

## Quick Install (All Packages)

### Method 1: Using uv (Recommended)

```bash
# Install all packages in one command
uv pip install -e .

# Or install with all optional dependencies
uv pip install -e ".[all,dev,test]"
```

### Method 2: Using the install script

```bash
# Run the install script
./scripts/install-all.sh
```

### Method 3: Using pip

```bash
# Install all packages
pip install -e .

# Or with all dependencies
pip install -e ".[all,dev,test]"
```

---

## What Gets Installed

When you run `uv pip install -e .`, all Phoenix Framework packages are installed:

✅ **job-server-core** - Core framework (jobs, datasources, config, migrations)  
✅ **job-server-api** - FastAPI REST API server  
✅ **job-server-cli** - Command-line tools  

---

## Installation Options

### Minimal Install (Core only)
```bash
cd packages/core
uv pip install -e .
```

### Core + API
```bash
uv pip install -e packages/core -e packages/api
```

### Core + CLI
```bash
uv pip install -e packages/core -e packages/cli
```

### Everything + Development Tools
```bash
uv pip install -e ".[all,dev,test]"
```

This installs:
- All core packages
- Development tools (ruff, black, mypy)
- Testing tools (pytest, pytest-asyncio, httpx)

---

## Verify Installation

After installation, verify everything works:

```bash
# Check CLI is available
phoenix --help

# Or
job-server --help

# Check version
python -c "import job_server_core; print(job_server_core.__version__)"
```

---

## Dependencies

### Runtime Dependencies (Installed automatically)
- **celery** - Background task processing
- **fastapi** - Web framework for API
- **uvicorn** - ASGI server
- **sqlalchemy** - Database ORM
- **alembic** - Database migrations
- **pydantic** - Data validation
- **redis** - Message broker (needs to be running)

### External Dependencies (Install separately)
```bash
# Redis (required for Celery)
docker run -d -p 6379:6379 redis:alpine

# PostgreSQL (optional, for databases)
docker run -d -p 5432:5432 \
  -e POSTGRES_USER=phoenix \
  -e POSTGRES_PASSWORD=phoenix_password \
  -e POSTGRES_DB=phoenix_db \
  postgres:15
```

---

## Development Installation

For contributing to Phoenix Framework:

```bash
# Clone the repository
git clone https://github.com/yourusername/phoenix-framework.git
cd phoenix-framework

# Install in development mode with all tools
uv pip install -e ".[all,dev,test]"

# Or use the setup script
./setup.sh
```

---

## Workspace Structure

Phoenix uses **uv workspace** for managing multiple packages:

```toml
# pyproject.toml (root)
[tool.uv.workspace]
members = ["packages/*"]

[tool.uv.sources]
job-server-core = { workspace = true }
job-server-api = { workspace = true }
job-server-cli = { workspace = true }
```

This allows:
- ✅ Single command installation: `uv pip install -e .`
- ✅ Local package references
- ✅ Consistent versioning across packages

---

## Troubleshooting

### Issue: `phoenix` or `job-server` command not found

**Solution:**
```bash
# Ensure you're in the virtual environment
source .venv/bin/activate

# Reinstall CLI package
uv pip install -e packages/cli --force-reinstall
```

### Issue: Import errors

**Solution:**
```bash
# Reinstall all packages
uv pip install -e . --force-reinstall
```

### Issue: `uv` not found

**Solution:**
```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or use pip
pip install uv
```

---

## Uninstall

To uninstall all Phoenix packages:

```bash
pip uninstall phoenix-framework job-server-core job-server-api job-server-cli
```

---

## Next Steps

After installation:

1. **Create a project**: `phoenix new-project my-project`
2. **Create a module**: `phoenix new-module analytics`
3. **Start Redis**: `docker run -d -p 6379:6379 redis:alpine`
4. **Start worker**: `phoenix worker`
5. **Start API**: `phoenix api`

See the [Quick Start Guide](QUICKSTART.md) for more details.

---

## Alternative: Install from PyPI (Future)

Once published to PyPI:

```bash
# Install from PyPI
pip install phoenix-framework

# Or with uv
uv pip install phoenix-framework
```

---

**That's it! Phoenix Framework is now installed and ready to use! 🚀**
