# 📦 Package Installation - Complete Guide

## ✨ Install All Packages with One Command

Phoenix Framework uses **uv workspace** to manage all packages. You can install everything with a single command!

---

## 🚀 Quick Install

### Recommended: Using `uv` (Fast!)

```bash
# Install all packages at once
uv pip install -e .
```

That's it! ✅ This installs:
- `job-server-core` (Core framework)
- `job-server-api` (FastAPI server)
- `job-server-cli` (CLI tools)

### Alternative: Using setup script

```bash
# Automated setup (creates venv + installs packages)
./setup.sh
```

### With Development Tools

```bash
# Install with testing and dev tools
uv pip install -e ".[all,dev,test]"
```

---

## 🎯 What This Does

When you run `uv pip install -e .`, the workspace configuration automatically installs all sub-packages:

```toml
# pyproject.toml (root)
[tool.uv.workspace]
members = ["packages/*"]  # Discovers all packages in packages/

[project]
dependencies = [
    "job-server-core",   # ← Installed from packages/core
    "job-server-api",    # ← Installed from packages/api
    "job-server-cli"     # ← Installed from packages/cli
]
```

**Benefits:**
- ✅ **One command** installs all packages
- ✅ **Editable mode** (`-e`) - changes reflect immediately
- ✅ **Local references** - no need to publish to PyPI
- ✅ **Consistent versions** across all packages

---

## 📋 Installation Options

### Option 1: Everything (Recommended for Development)

```bash
# Install all packages + dev tools + tests
uv pip install -e ".[all,dev,test]"
```

**Includes:**
- All Phoenix packages (core, api, cli)
- Development tools (ruff, black, mypy)
- Testing tools (pytest, pytest-asyncio, httpx)

### Option 2: Runtime Only

```bash
# Just the packages needed to run Phoenix
uv pip install -e .
```

**Includes:**
- job-server-core
- job-server-api
- job-server-cli

### Option 3: Individual Packages

If you only need specific packages:

```bash
# Core only
uv pip install -e packages/core

# Core + CLI
uv pip install -e packages/core -e packages/cli

# Core + API
uv pip install -e packages/core -e packages/api
```

---

## 🔧 Workspace Configuration Explained

### Root `pyproject.toml`

```toml
[project]
name = "phoenix-framework"
dependencies = [
    "job-server-core",
    "job-server-api", 
    "job-server-cli"
]

[tool.uv.workspace]
members = ["packages/*"]  # Auto-discover all packages

[tool.uv.sources]
# Tell uv these are workspace packages (not from PyPI)
job-server-core = { workspace = true }
job-server-api = { workspace = true }
job-server-cli = { workspace = true }
```

### Package Definitions

Each package has its own `pyproject.toml`:

```
packages/
├── core/
│   └── pyproject.toml     # Defines job-server-core
├── api/
│   └── pyproject.toml     # Defines job-server-api
└── cli/
    └── pyproject.toml     # Defines job-server-cli
```

---

## ✅ Verify Installation

After installation, check everything works:

```bash
# Check CLI is available
phoenix --help
# or
job-server --help

# Check packages are installed
python -c "import job_server_core; print('Core:', job_server_core.__version__)"
python -c "import job_server_cli; print('CLI installed!')"
python -c "import job_server_api; print('API installed!')"

# List installed packages
pip list | grep job-server
```

**Expected output:**
```
job-server-api   0.1.0  /path/to/packages/api
job-server-cli   0.1.0  /path/to/packages/cli
job-server-core  0.1.0  /path/to/packages/core
phoenix-framework 0.1.0  /path/to/project
```

---

## 🔄 Update/Reinstall

### Reinstall all packages

```bash
# Force reinstall everything
uv pip install -e . --force-reinstall
```

### Update dependencies

```bash
# Upgrade all dependencies to latest versions
uv pip install -e . --upgrade
```

### Sync workspace

```bash
# Sync all workspace packages
uv sync
```

---

## 🐍 Virtual Environment

### Create and activate

```bash
# Create venv
uv venv

# Activate (Linux/Mac)
source .venv/bin/activate

# Activate (Windows)
.venv\Scripts\activate

# Install packages
uv pip install -e .
```

### Without venv (system-wide)

```bash
# Install globally (not recommended)
sudo uv pip install -e .
```

---

## 📦 What Each Package Contains

### 1. **job-server-core** (packages/core)
- Job base classes (`JobBase`, `MonitoredJob`)
- Celery app configuration
- Configuration system (`settings`)
- Datasource manager
- Module registry
- Migration system
- Testing harness

```bash
# Install just core
uv pip install -e packages/core
```

### 2. **job-server-api** (packages/api)
- FastAPI application
- REST API endpoints
- Auto-discovery for module routers
- Prometheus metrics
- Health checks

```bash
# Install core + API
uv pip install -e packages/core -e packages/api
```

### 3. **job-server-cli** (packages/cli)
- Command-line tools
- `phoenix` / `job-server` commands
- Module scaffolding
- Migration commands
- Worker/API launchers

```bash
# Install core + CLI
uv pip install -e packages/core -e packages/cli
```

---

## 🔍 Troubleshooting

### Problem: Command not found

```bash
# ❌ Error: phoenix: command not found
```

**Solutions:**
1. Activate virtual environment:
   ```bash
   source .venv/bin/activate
   ```

2. Reinstall CLI package:
   ```bash
   uv pip install -e packages/cli --force-reinstall
   ```

3. Check installation:
   ```bash
   pip show job-server-cli
   ```

### Problem: Import errors

```bash
# ❌ ImportError: No module named 'job_server_core'
```

**Solution:**
```bash
# Reinstall all packages
uv pip install -e . --force-reinstall
```

### Problem: `uv` not found

**Solution:**
```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or with pip
pip install uv

# Add to PATH
export PATH="$HOME/.cargo/bin:$PATH"
```

### Problem: Version conflicts

**Solution:**
```bash
# Clean install
rm -rf .venv
uv venv
source .venv/bin/activate
uv pip install -e .
```

---

## 🆚 Comparison: Old vs New

### ❌ Old Way (Manual)

```bash
# Had to install each package separately
cd packages/core && pip install -e . && cd ../..
cd packages/api && pip install -e . && cd ../..
cd packages/cli && pip install -e . && cd ../..
```

### ✅ New Way (Workspace)

```bash
# One command installs all
uv pip install -e .
```

---

## 📚 Alternative Installation Methods

### Using regular pip (without uv)

```bash
# Install in editable mode
pip install -e .

# With optional dependencies
pip install -e ".[all,dev,test]"
```

### Using setup.py (if you have one)

```bash
python setup.py develop
```

### Docker (no local install needed)

```bash
# Build and run everything in Docker
docker-compose up -d
```

---

## 🎓 Best Practices

1. **Always use editable mode (`-e`)** for development
   - Changes to code reflect immediately
   - No need to reinstall after edits

2. **Use virtual environments**
   - Isolates dependencies
   - Prevents conflicts with system packages

3. **Install with `[dev,test]` for development**
   - Gets all tools you need
   - Consistent development environment

4. **Use `uv` instead of `pip`**
   - Faster installation
   - Better dependency resolution
   - Built-in workspace support

---

## 🚀 Quick Start After Installation

```bash
# 1. Install everything
uv pip install -e ".[all,dev,test]"

# 2. Start Redis
docker run -d -p 6379:6379 redis:alpine

# 3. Create a module
phoenix new-module analytics

# 4. Install the module
cd modules/analytics && uv pip install -e . && cd ../..

# 5. Start services
phoenix worker  # Terminal 1
phoenix api     # Terminal 2

# 6. Test it
curl http://localhost:8000/docs
```

---

## 📖 See Also

- [Installation Guide](INSTALLATION.md) - Detailed installation instructions
- [Quick Start](QUICKSTART.md) - Get started in 5 minutes
- [Development Setup](DEVELOPMENT.md) - Contributing guide

---

**All packages installed! You're ready to build with Phoenix! 🔥**
