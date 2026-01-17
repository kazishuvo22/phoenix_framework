# 🔧 Running Modules - Complete Guide

## Overview

Phoenix Framework allows you to run:
1. **All modules** together (default)
2. **Specific modules** only
3. **Multiple selected modules**

This is useful for:
- Development (run only the module you're working on)
- Scaling (run different modules on different workers)
- Testing (isolate modules for testing)

---

## 🚀 Quick Commands

### List All Installed Modules
```bash
job-server list-modules
```

**Output:**
```
📦 Installed Phoenix Modules:

  1. hello-world
     Module: hello_world.jobs

  2. analytics
     Module: analytics_module.jobs

  3. user-management
     Module: user_management.jobs

Total: 3 module(s)

💡 Usage:
  Run all:          job-server worker
  Run specific:     job-server worker --modules hello-world
  Run multiple:     job-server worker --modules hello-world,analytics
```

---

## 📋 Running Workers

### 1. Run All Modules (Default)
```bash
job-server worker
```

**What Happens:**
- Loads ALL installed modules
- Worker processes jobs from all modules
- All job queues are consumed

### 2. Run Specific Module
```bash
job-server worker --modules analytics
```

**What Happens:**
- Loads ONLY the `analytics` module
- Worker processes only analytics jobs
- Other modules' jobs ignored

### 3. Run Multiple Modules
```bash
job-server worker --modules analytics,user-management
```

**What Happens:**
- Loads `analytics` and `user-management` modules
- Worker processes jobs from these two modules only
- Other modules ignored

### 4. Run with Custom Queues
```bash
job-server worker --queues high,normal
```

**What Happens:**
- Loads all modules
- Worker consumes only from `high` and `normal` queues
- Useful for queue prioritization

### 5. Combined: Modules + Queues
```bash
job-server worker --modules analytics --queues high
```

**What Happens:**
- Loads only `analytics` module
- Consumes only from `high` queue
- Maximum specificity

---

## 🎯 Use Cases

### Use Case 1: Development

```bash
# You're working on analytics module
# Only run that module to avoid interference

job-server worker --modules analytics
```

### Use Case 2: Microservice Architecture

```bash
# Server 1: User-related services
job-server worker --modules user-management,authentication

# Server 2: Payment-related services
job-server worker --modules payments,billing

# Server 3: Analytics services
job-server worker --modules analytics,reporting
```

### Use Case 3: Resource Allocation

```bash
# High-priority worker (more resources)
job-server worker --modules payments --queues high

# Normal-priority worker
job-server worker --queues normal,low
```

### Use Case 4: Testing

```bash
# Test analytics module in isolation
job-server worker --modules analytics

# In another terminal, trigger analytics jobs
curl -X POST http://localhost:8000/jobs/trigger \
  -H "Content-Type: application/json" \
  -d '{"task_name": "analytics_module.hello", "kwargs": {"name": "Test"}}'
```

---

## 📊 Makefile Integration

Your project's Makefile automatically includes module running commands:

### Run All Modules
```bash
make worker
```

### Run Specific Module
```bash
make worker-module name=analytics
```

### List Modules
```bash
make list-modules
```

---

## 🐳 Docker & Docker Compose

### Run All Modules (Default)
```bash
docker-compose up worker
```

### Run Specific Module
```yaml
# docker-compose.yml
services:
  worker-analytics:
    build:
      context: .
      target: worker
    depends_on:
      redis:
        condition: service_healthy
    environment:
      - PHOENIX_WORKER_MODULES=analytics
    command: job-server worker --modules analytics

  worker-payments:
    build:
      context: .
      target: worker
    depends_on:
      redis:
        condition: service_healthy
    environment:
      - PHOENIX_WORKER_MODULES=payments
    command: job-server worker --modules payments
```

Then run:
```bash
docker-compose up worker-analytics worker-payments
```

---

## 🔍 How It Works

### Module Filtering Mechanism

1. **Environment Variable**: `PHOENIX_WORKER_MODULES`
   ```bash
   export PHOENIX_WORKER_MODULES="analytics,payments"
   job-server worker
   ```

2. **CLI Flag**: `--modules`
   ```bash
   job-server worker --modules analytics,payments
   ```

3. **Worker Discovery Process**:
   ```
   Worker starts
   ↓
   Checks PHOENIX_WORKER_MODULES
   ↓
   If set, filters modules
   ↓
   Loads only specified modules
   ↓
   Registers only those jobs
   ↓
   Ready to process jobs
   ```

### What Gets Loaded

**All Modules:**
```
--- Discovering Phoenix Job Modules ---
  ✓ Loading 'hello-world' from 'hello_world.jobs'...
  ✓ Loading 'analytics' from 'analytics_module.jobs'...
  ✓ Loading 'user-management' from 'user_management.jobs'...
✓ Loaded 3 job module(s)
```

**Filtered Modules:**
```
--- Discovering Phoenix Job Modules ---
🔍 Filtering for modules: analytics
  ✓ Loading 'analytics' from 'analytics_module.jobs'...
  ✗ Skipping 'hello-world' (not in filter)
  ✗ Skipping 'user-management' (not in filter)
✓ Loaded 1 job module(s)
```

---

## 💡 Advanced Patterns

### Pattern 1: Module-Specific Workers with Scaling

```bash
# Terminal 1: High-priority analytics (2 workers)
job-server worker --modules analytics --concurrency 2

# Terminal 2: User management
job-server worker --modules user-management

# Terminal 3: Everything else
job-server worker
```

### Pattern 2: Environment-Based Configuration

```bash
# .env.production
PHOENIX_WORKER_MODULES=analytics,payments

# Then just run
job-server worker
# Automatically uses only analytics and payments
```

### Pattern 3: Dynamic Module Loading

```bash
# Get list of modules from API
MODULES=$(curl -s http://localhost:8000/modules | jq -r '.modules[].name' | tr '\n' ',')

# Run worker with those modules
job-server worker --modules "${MODULES%,}"
```

---

## 🎛️ Configuration Examples

### Example 1: Dedicated Workers
```bash
# Production setup with dedicated workers

# Worker 1: Critical services (high resources)
job-server worker \
  --modules payments,billing \
  --concurrency 10 \
  --max-tasks-per-child 100

# Worker 2: Background services (normal resources)
job-server worker \
  --modules analytics,reporting \
  --concurrency 4

# Worker 3: Low-priority tasks
job-server worker \
  --modules email-service,notifications \
  --concurrency 2 \
  --queues low
```

### Example 2: Development Multi-Module
```bash
# Run multiple modules you're actively developing
job-server worker --modules \
  analytics,user-management,payments
```

### Example 3: Testing Specific Module
```bash
# Isolated testing environment
job-server worker \
  --modules test-module \
  --loglevel debug
```

---

## 📈 Monitoring & Debugging

### Check Which Modules Are Loaded
```bash
# API endpoint shows loaded tasks
curl http://localhost:8000/tasks

# Registry shows all modules
curl http://localhost:8000/registry/modules
```

### Worker Logs
```bash
# Start worker with debug logging
job-server worker --modules analytics --loglevel debug
```

**Output:**
```
--- Discovering Phoenix Job Modules ---
🔍 Filtering for modules: analytics
  ✓ Loading 'analytics' from 'analytics_module.jobs'...
  ✗ Skipping 'hello-world' (not in filter)
✓ Loaded 1 job module(s)

[tasks]
  . analytics_module.hello
  . analytics_module.example_cross_module

[2024-01-23 10:30:15] celery.worker.consumer ready.
```

---

## ⚠️ Important Notes

### 1. Module Names vs Python Package Names
```bash
# Module name (from entry point)
job-server worker --modules analytics

# NOT the Python package name
job-server worker --modules analytics_module  # ❌ Wrong
```

### 2. Case Sensitivity
```bash
# Module names are case-sensitive
job-server worker --modules Analytics  # ❌ Won't work
job-server worker --modules analytics  # ✓ Correct
```

### 3. Module Must Be Installed
```bash
# Module must be installed with pip/uv
cd modules/analytics
uv pip install -e .

# Then it can be run
job-server worker --modules analytics
```

### 4. No Spaces in Module List
```bash
# ❌ Wrong (spaces not allowed)
job-server worker --modules "analytics, payments"

# ✓ Correct (no spaces)
job-server worker --modules analytics,payments
```

---

## 🔧 Troubleshooting

### Problem: Module Not Found
```
⚠️  No matching job modules found for filter: analytics
```

**Solution:**
```bash
# 1. Check module is installed
pip list | grep analytics

# 2. List available modules
job-server list-modules

# 3. Verify entry point in pyproject.toml
cat modules/analytics/pyproject.toml | grep entry-points
```

### Problem: Worker Starts But No Jobs Load
```
✓ Loaded 1 job module(s)
[tasks]
  (empty)
```

**Solution:**
```bash
# Check jobs.py has proper decorators
cat modules/analytics/analytics_module/jobs.py

# Ensure @celery_app.task is used
# Reinstall module
cd modules/analytics
uv pip install -e . --force-reinstall
```

### Problem: Jobs from Wrong Module Execute
**Solution:**
```bash
# Ensure PHOENIX_WORKER_MODULES is not set globally
unset PHOENIX_WORKER_MODULES

# Then run with explicit flag
job-server worker --modules analytics
```

---

## 📚 Summary

| Command | Runs |
|---------|------|
| `job-server worker` | All modules |
| `job-server worker --modules analytics` | Only analytics |
| `job-server worker --modules analytics,payments` | analytics + payments |
| `job-server worker --queues high` | All modules, only high queue |
| `job-server list-modules` | List available modules |
| `make worker` | All modules (via Makefile) |
| `make worker-module name=analytics` | Only analytics (via Makefile) |

---

## ✅ Best Practices

1. **Development**: Run only the module you're working on
2. **Production**: Run all modules or use dedicated workers per service
3. **Testing**: Isolate modules for testing
4. **Monitoring**: Use `list-modules` to verify what's available
5. **Logging**: Use `--loglevel debug` during development
6. **Scaling**: Run multiple workers with different module sets

**You now have complete control over which modules run! 🚀**
