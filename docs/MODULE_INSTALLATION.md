# 📦 Module Installation & Uninstallation Guide

## Overview

This guide covers:
1. How to install modules
2. How to uninstall modules
3. How installed modules work
4. Module lifecycle
5. Troubleshooting

---

## 🔧 Installing Modules

### Method 1: Install Single Module

```bash
# Navigate to module directory
cd modules/analytics

# Install in editable mode
uv pip install -e .
# or
pip install -e .

# Return to project root
cd ../..
```

### Method 2: Install All Modules (Recommended)

```bash
# From project root
make install
```

This automatically installs:
- Project dependencies
- All modules in `modules/` directory

### Method 3: Install Specific Module from Project Root

```bash
# Install without changing directory
uv pip install -e modules/analytics
```

### Verify Installation

```bash
# Check if module is installed
job-server list-modules

# Should show:
# 📦 Installed Phoenix Modules:
#   1. analytics ✓
#      Module: analytics_module.jobs
#      Status: Installed
```

---

## 🗑️ Uninstalling Modules

### Method 1: Using CLI Command (Recommended)

```bash
# Interactive (asks for confirmation)
job-server uninstall-module analytics

# Force (no confirmation)
job-server uninstall-module analytics --force
```

**Output:**
```
🗑️  Uninstalling module: analytics

  Module: analytics
  Package: analytics

  This will remove the module from your Python environment.
  The module files will remain in modules/analytics/

  Proceed with uninstallation? [y/N]: y

  Uninstalling analytics...

✅ Module 'analytics' uninstalled successfully!

  💡 Note:
     - Module files remain in modules/analytics/
     - To reinstall: cd modules/analytics && uv pip install -e .
     - To remove files: rm -rf modules/analytics/
```

### Method 2: Using pip Directly

```bash
# Uninstall module package
uv pip uninstall analytics -y
```

### Method 3: Remove Module Files Completely

```bash
# Uninstall from Python environment
job-server uninstall-module analytics --force

# Remove module files
rm -rf modules/analytics
```

---

## 🔍 How Installed Modules Work

### 1. Module Discovery Process

```
Worker/API Starts
    ↓
Discovers entry points (via importlib.metadata)
    ↓
Loads modules registered under "job_server.jobs"
    ↓
Imports module's jobs.py
    ↓
Celery tasks are registered
    ↓
Worker is ready to process jobs
```

### 2. Entry Point Registration

When you install a module with `pip install -e .`, it registers entry points defined in `pyproject.toml`:

```toml
# modules/analytics/pyproject.toml
[project.entry-points."job_server.jobs"]
analytics = "analytics_module.jobs"
```

This tells Python:
- **Group**: `job_server.jobs`
- **Name**: `analytics`
- **Module**: `analytics_module.jobs`

### 3. Job Registration

When the module is loaded, jobs are registered:

```python
# modules/analytics/analytics_module/jobs.py
from job_server_core.celery_app import celery_app
from job_server_core.jobs.monitored_job import MonitoredJob

@celery_app.task(bind=True, base=MonitoredJob, name="analytics_module.process_data")
async def process_data(self, data_id: str):
    # Job logic here
    return {"status": "processed"}
```

**What happens:**
1. `@celery_app.task` decorator registers the task with Celery
2. Task name: `analytics_module.process_data`
3. Task is now available to all workers
4. Can be triggered via API or directly

### 4. Worker Loading

```bash
# Start worker
job-server worker

# Output shows discovery:
--- Discovering Phoenix Job Modules ---
  ✓ Loading 'analytics' from 'analytics_module.jobs'...
✓ Loaded 1 job module(s)

[tasks]
  . analytics_module.process_data
  . analytics_module.generate_report
```

---

## 📋 Module Lifecycle

### Stage 1: Creation
```bash
job-server new-module analytics --api --migrations
```

**Result:**
- Module directory created
- Files scaffolded
- Not yet usable

### Stage 2: Installation
```bash
cd modules/analytics
uv pip install -e .
```

**Result:**
- Python package installed
- Entry points registered
- Module discoverable

### Stage 3: Loading
```bash
job-server worker
```

**Result:**
- Module discovered via entry points
- Jobs imported and registered
- Worker ready to process jobs

### Stage 4: Execution
```bash
# Trigger job
curl -X POST http://localhost:8000/jobs/trigger \
  -H "Content-Type: application/json" \
  -d '{"task_name": "analytics_module.process_data", "kwargs": {"data_id": "123"}}'
```

**Result:**
- Job queued in Celery
- Worker picks up job
- Job executes
- Result returned

### Stage 5: Uninstallation
```bash
job-server uninstall-module analytics
```

**Result:**
- Python package removed
- Entry points deregistered
- Module no longer discoverable
- Files remain on disk

### Stage 6: Deletion (Optional)
```bash
rm -rf modules/analytics
```

**Result:**
- All module files deleted
- Cannot be reinstalled without recreating

---

## 🎯 Understanding Installation

### What Gets Installed?

```bash
cd modules/analytics
uv pip install -e .
```

**Creates:**
1. **Entry point registration**
   - Registered in Python's `entry_points()` system
   - Discoverable by `importlib.metadata`

2. **Package link**
   - Creates `.egg-link` file in site-packages
   - Points to module directory
   - Changes to code are immediately reflected

3. **Dependencies**
   - Installs required packages
   - From `dependencies` in `pyproject.toml`

### Editable Install (`-e`)

The `-e` flag means "editable install":
- Code changes take effect immediately
- No need to reinstall after editing
- Perfect for development

**Without `-e`:**
```bash
pip install modules/analytics  # Not recommended for development
```
- Copies files to site-packages
- Need to reinstall after each change

---

## 🔧 How Jobs Work

### Job Definition

```python
# modules/analytics/analytics_module/jobs.py
from job_server_core.celery_app import celery_app
from job_server_core.jobs.monitored_job import MonitoredJob

@celery_app.task(bind=True, base=MonitoredJob, name="analytics_module.process_data")
async def process_data(self, data_id: str):
    """
    Process analytics data.
    
    Args:
        data_id: ID of data to process
        
    Returns:
        dict: Processing result
    """
    # Job logic
    result = await perform_analysis(data_id)
    return {"status": "completed", "result": result}
```

### Job Execution Flow

```
1. Job Triggered
   ↓
2. Added to Celery Queue (Redis)
   ↓
3. Worker picks up job
   ↓
4. Worker loads module (if not loaded)
   ↓
5. Worker executes job function
   ↓
6. Result stored in backend (Redis)
   ↓
7. Result retrievable via API or .get()
```

### Triggering Jobs

**Method 1: Via API**
```bash
curl -X POST http://localhost:8000/jobs/trigger \
  -H "Content-Type: application/json" \
  -d '{
    "task_name": "analytics_module.process_data",
    "kwargs": {"data_id": "123"}
  }'
```

**Method 2: Via Python**
```python
from analytics_module.jobs import process_data

# Async (returns immediately)
result = process_data.delay(data_id="123")
task_id = result.id

# Wait for result
output = result.get(timeout=60)
print(output)  # {"status": "completed", ...}
```

**Method 3: Via Celery Beat (Scheduled)**
```python
from job_server_core.scheduler import schedule_task

schedule_task(
    "analytics_module.process_data",
    schedule=crontab(hour=2, minute=0),  # 2 AM daily
    kwargs={"data_id": "daily_report"}
)
```

---

## 🐛 Troubleshooting

### Problem: Module Not Found After Installation

```bash
$ job-server list-modules
  ⚠️  No modules found.
```

**Solutions:**

1. **Check installation:**
```bash
pip list | grep analytics
# Should show: analytics    0.1.0    /path/to/modules/analytics
```

2. **Verify entry points:**
```bash
python -c "import importlib.metadata; print(list(importlib.metadata.entry_points(group='job_server.jobs')))"
```

3. **Reinstall:**
```bash
cd modules/analytics
pip uninstall analytics -y
uv pip install -e .
```

4. **Check pyproject.toml:**
```bash
cat modules/analytics/pyproject.toml | grep -A 2 "entry-points"
```

### Problem: Jobs Not Loading

```bash
--- Discovering Phoenix Job Modules ---
  ✓ Loading 'analytics' from 'analytics_module.jobs'...
✓ Loaded 1 job module(s)

[tasks]
  (empty)
```

**Solutions:**

1. **Check jobs.py has decorators:**
```python
# Ensure @celery_app.task is used
@celery_app.task(bind=True, base=MonitoredJob, name="analytics_module.my_job")
async def my_job(self):
    pass
```

2. **Check imports:**
```python
# jobs.py must import celery_app
from job_server_core.celery_app import celery_app
```

3. **Restart worker:**
```bash
# Stop worker (Ctrl+C)
# Start again
job-server worker
```

### Problem: Module Uninstall Fails

```bash
$ job-server uninstall-module analytics
  ❌ Module 'analytics' is not installed.
```

**Solutions:**

1. **Check actual package name:**
```bash
pip list | grep analytics
```

2. **Uninstall directly:**
```bash
pip uninstall analytics -y
```

3. **Check for multiple installations:**
```bash
pip list | grep -i analyt
```

### Problem: Changes Not Reflected

**Symptom:** Modified code doesn't execute

**Solutions:**

1. **Ensure editable install:**
```bash
pip list -e | grep analytics
# Should show path
```

2. **Restart worker:**
```bash
# Workers don't hot-reload by default
# Stop and restart worker
```

3. **Check you're editing correct file:**
```bash
# Find where Python imports from
python -c "import analytics_module; print(analytics_module.__file__)"
```

---

## 📊 Command Summary

| Task | Command |
|------|---------|
| **List installed** | `job-server list-modules` |
| **List all (installed + not)** | `job-server list-modules --available` |
| **Install module** | `cd modules/NAME && uv pip install -e .` |
| **Install all modules** | `make install` |
| **Uninstall module** | `job-server uninstall-module NAME` |
| **Uninstall (force)** | `job-server uninstall-module NAME --force` |
| **Remove files** | `rm -rf modules/NAME` |
| **Verify installation** | `pip list \| grep NAME` |
| **Check entry points** | `python -c "import importlib.metadata; ..."` |

---

## ✅ Best Practices

### 1. **Use Editable Installs**
```bash
# Always use -e flag
uv pip install -e modules/analytics
```

### 2. **Install All at Once**
```bash
# Use make command
cd src/my-project
make install
```

### 3. **Uninstall Before Removing Files**
```bash
# Proper cleanup
job-server uninstall-module analytics
rm -rf modules/analytics
```

### 4. **Verify After Installation**
```bash
# Always check
job-server list-modules
```

### 5. **Restart Workers After Changes**
```bash
# For non-editable changes or major updates
# Stop worker (Ctrl+C)
job-server worker
```

---

## 🎓 Quick Reference

### Fresh Module Setup
```bash
# 1. Create
job-server new-module analytics

# 2. Install
cd modules/analytics
uv pip install -e .
cd ../..

# 3. Verify
job-server list-modules

# 4. Start worker
job-server worker

# 5. Test
curl -X POST http://localhost:8000/jobs/trigger \
  -d '{"task_name": "analytics_module.hello", "kwargs": {}}'
```

### Module Removal
```bash
# 1. Uninstall
job-server uninstall-module analytics

# 2. Verify
job-server list-modules

# 3. Remove files (optional)
rm -rf modules/analytics
```

---

**Now you understand the complete module lifecycle! 🚀**
