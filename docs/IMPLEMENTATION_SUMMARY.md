# 🔗 Cross-Module Communication - Implementation Summary

## ✅ What Was Implemented

### 1. **Module Registry System** 
Created `packages/core/job_server_core/module_registry.py` with:

- **ModuleRegistry class**: Central registry for all module datasources and settings
- **Auto-registration**: Modules register themselves on import
- **Cross-module access**: Get datasources and settings from any module
- **Debugging utilities**: List modules, datasources, configurations

### 2. **Auto-Registration in Modules**
Updated both existing modules:
- `modules/my-module/my_module/__init__.py` 
- `modules/my-test-module/my_test_module/__init__.py`

Now automatically register when imported using:
```python
auto_register_module("module_name", Path(__file__).parent.parent)
```

### 3. **Framework Integration**
Updated `packages/core/job_server_core/framework.py` to expose:
- `datasource_manager` - For shared framework datasources
- `module_registry` - For cross-module access

### 4. **Example Implementation**
Created `modules/my-test-module/my_test_module/cross_module_example.py` with:
- Cross-module datasource access examples
- Multi-module workflow patterns
- Registry inspection utilities

### 5. **API Endpoints**
Added to `packages/api/job_server_api/main.py`:
- `GET /registry/modules` - List all registered modules
- `GET /registry/datasources` - Show all datasources (shared + module-specific)

### 6. **Root Configuration**
Created `settings.toml` for shared framework configuration with:
- Shared datasources section
- API and Celery settings
- Custom framework settings

### 7. **Documentation**
Created comprehensive guides:
- `docs/CROSS_MODULE_COMMUNICATION.md` - Full guide with examples
- `docs/QUICK_REFERENCE_CROSS_MODULE.md` - Quick reference card

### 8. **Tests**
Created `tests/test_cross_module.py` with:
- Module registration tests
- Cross-module datasource access tests
- Settings retrieval tests
- Error handling tests

---

## 🎯 Three-Tier Architecture

### Tier 1: Shared Framework Datasources
**File**: `settings.toml` (root)
```toml
[job_server.datasources.shared_users_db]
provider = "pgsql"
url = "postgresql+asyncpg://..."
```

**Access**:
```python
from job_server_core.framework import datasource_manager
session = await datasource_manager.get_session("shared_users_db")
```

### Tier 2: Module-Specific Datasources  
**File**: `modules/my-module/settings.toml`
```toml
[datasources.main_db]
provider = "pgsql"
url = "postgresql+asyncpg://..."
```

**Access (within module)**:
```python
from job_server_core.module_registry import module_registry
session = await module_registry.get_module_session("my_module", "main_db")
```

### Tier 3: Cross-Module Access
**Module A accessing Module B's datasource**:
```python
from job_server_core.module_registry import module_registry

# Access another module's DB
other_db = await module_registry.get_module_session("other_module", "main_db")

# Access another module's settings
api_key = module_registry.get_module_setting("other_module", "api_key")
```

---

## 🚀 How to Use

### Step 1: Ensure Your Module is Registered
In your module's `__init__.py`:
```python
from pathlib import Path
from job_server_core.module_registry import auto_register_module

auto_register_module("my_module", Path(__file__).parent.parent)
```

### Step 2: Access Other Modules
In your job:
```python
from job_server_core.framework import module_registry

@celery_app.task(bind=True, base=MonitoredJob)
async def my_job(self):
    # Access another module's datasource
    session = await module_registry.get_module_session("other_module", "main_db")
    
    # Access another module's settings
    setting = module_registry.get_module_setting("other_module", "key")
```

### Step 3: Test Your Setup
```bash
# Run tests
pytest tests/test_cross_module.py

# Or check via API
curl http://localhost:8000/registry/modules
curl http://localhost:8000/registry/datasources
```

---

## 📋 API Endpoints for Registry

### List Registered Modules
```bash
GET http://localhost:8000/registry/modules
```

**Response**:
```json
{
  "total_modules": 2,
  "modules": [
    {
      "name": "my_module",
      "datasources": ["main_db"],
      "custom_settings": {"my_api_key": "..."},
      "has_datasources": true
    },
    {
      "name": "my_test_module", 
      "datasources": ["main_db"],
      "custom_settings": {"my_api_key": "..."},
      "has_datasources": true
    }
  ],
  "datasource_map": {
    "my_module": ["main_db"],
    "my_test_module": ["main_db"]
  }
}
```

### List All Datasources
```bash
GET http://localhost:8000/registry/datasources
```

**Response**:
```json
{
  "shared_datasources": ["shared_users_db"],
  "module_datasources": {
    "my_module": ["main_db"],
    "my_test_module": ["main_db"]
  },
  "total_shared": 1,
  "total_modules": 2
}
```

---

## 🧪 Testing

Run the cross-module tests:
```bash
# Install test dependencies
uv pip install -e ".[test]"

# Run tests
pytest tests/test_cross_module.py -v

# Run with coverage
pytest tests/test_cross_module.py --cov=job_server_core.module_registry
```

---

## 📁 Files Created/Modified

### Created:
- ✅ `packages/core/job_server_core/module_registry.py` - Registry implementation
- ✅ `modules/my-test-module/my_test_module/cross_module_example.py` - Examples
- ✅ `docs/CROSS_MODULE_COMMUNICATION.md` - Full documentation
- ✅ `docs/QUICK_REFERENCE_CROSS_MODULE.md` - Quick reference
- ✅ `tests/test_cross_module.py` - Test suite
- ✅ `settings.toml` - Root configuration
- ✅ `docs/IMPLEMENTATION_SUMMARY.md` - This file

### Modified:
- ✅ `packages/core/job_server_core/framework.py` - Added registry export
- ✅ `packages/api/job_server_api/main.py` - Added registry endpoints
- ✅ `modules/my-module/my_module/__init__.py` - Added auto-registration
- ✅ `modules/my-test-module/my_test_module/__init__.py` - Added auto-registration

---

## 🎓 Key Concepts

### 1. Shared vs Module Datasources
- **Shared**: Common data (users, auth) → Root `settings.toml`
- **Module**: Domain-specific data → Module `settings.toml`

### 2. Auto-Registration Pattern
Modules self-register when imported, no central configuration needed.

### 3. Namespaced Access
Each module's datasources are isolated by module name to avoid conflicts.

### 4. Settings Inheritance
- Framework settings: `settings.toml` (root)
- Module settings: `modules/*/settings.toml`
- Modules can access both

---

## ⚠️ Important Notes

### 1. Database Isolation
While modules CAN access each other's databases, this should be done carefully:
- ✅ **Good**: Read-only cross-module queries
- ✅ **Good**: Coordinated writes with clear ownership
- ❌ **Bad**: Random writes to other modules' tables
- ❌ **Bad**: Bypassing module APIs

### 2. Transaction Boundaries
Cross-module database access doesn't support distributed transactions:
```python
# Each module's DB has its own transaction
async with module_a_db.begin():
    await module_a_db.execute(...)

# Separate transaction!
async with module_b_db.begin():
    await module_b_db.execute(...)
```

### 3. Module Dependencies
Document when your module depends on others:
```python
# In your module's README.md
## Dependencies
- Requires `user_module` for user authentication
- Optional: `notification_module` for alerts
```

---

## 🔄 Migration Path

### Old Code (Isolated):
```python
from job_server_core.config import settings
from job_server_core.framework import datasource_manager

# Could only access own datasources
session = await datasource_manager.get_session("main_db")
```

### New Code (Cross-Module):
```python
from job_server_core.framework import datasource_manager, module_registry

# Shared datasources
shared = await datasource_manager.get_session("shared_db")

# Own module
own = await module_registry.get_module_session("my_module", "main_db")

# Other module
other = await module_registry.get_module_session("other_module", "main_db")
```

---

## 📚 Documentation References

1. **Full Guide**: [`docs/CROSS_MODULE_COMMUNICATION.md`](CROSS_MODULE_COMMUNICATION.md)
2. **Quick Reference**: [`docs/QUICK_REFERENCE_CROSS_MODULE.md`](QUICK_REFERENCE_CROSS_MODULE.md)
3. **Example Code**: [`modules/my-test-module/my_test_module/cross_module_example.py`](../modules/my-test-module/my_test_module/cross_module_example.py)
4. **Tests**: [`tests/test_cross_module.py`](../tests/test_cross_module.py)

---

## ✨ Next Steps

### 1. Test the Implementation
```bash
# Start Redis
docker run -d -p 6379:6379 redis:alpine

# Install packages
uv pip install -e packages/core
uv pip install -e packages/api
uv pip install -e packages/cli
uv pip install -e modules/my-module
uv pip install -e modules/my-test-module

# Start worker
job-server worker

# In another terminal, start API
job-server api

# Test the registry endpoint
curl http://localhost:8000/registry/modules | jq
```

### 2. Try the Example Job
```python
# In Python REPL or script
from my_test_module.cross_module_example import cross_module_job

result = cross_module_job.delay(user_id=123)
print(result.get(timeout=10))
```

### 3. Create Your Own Cross-Module Job
```python
# In your module
from job_server_core.framework import module_registry

@celery_app.task(bind=True, base=MonitoredJob)
async def my_cross_module_job(self):
    # Access another module
    session = await module_registry.get_module_session("other_module", "main_db")
    # Do something with it
    return {"status": "success"}
```

---

## 🎉 Success Criteria

You'll know it's working when:

1. ✅ `curl http://localhost:8000/registry/modules` shows all modules
2. ✅ `curl http://localhost:8000/registry/datasources` shows all datasources
3. ✅ Jobs can access other modules' datasources
4. ✅ Tests pass: `pytest tests/test_cross_module.py`
5. ✅ No errors in worker/API logs about module registration

---

**Your cross-module communication system is now ready! 🚀**
