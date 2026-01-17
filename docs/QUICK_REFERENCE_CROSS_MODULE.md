# Cross-Module Communication - Quick Reference

## 🎯 Three Ways to Access Data

### 1. **Shared Datasources** (All Modules)
```python
from job_server_core.framework import datasource_manager

# Access shared database defined in root settings.toml
session = await datasource_manager.get_session("shared_users_db")
```

### 2. **Own Module's Datasources**
```python
from job_server_core.module_registry import module_registry

# Access your own module's datasource
session = await module_registry.get_module_session("my_module", "main_db")
```

### 3. **Other Module's Datasources**
```python
from job_server_core.module_registry import module_registry

# Access another module's datasource
other_session = await module_registry.get_module_session("other_module", "main_db")

# Get another module's settings
api_key = module_registry.get_module_setting("other_module", "api_key")
```

---

## 📋 Complete Example

```python
from job_server_core.jobs.monitored_job import MonitoredJob
from job_server_core.celery_app import celery_app
from job_server_core.framework import datasource_manager, module_registry

@celery_app.task(bind=True, base=MonitoredJob)
async def multi_module_job(self, user_id: int):
    # 1. Shared datasource
    shared_db = await datasource_manager.get_session("shared_users_db")
    
    # 2. Own module's datasource
    own_db = await module_registry.get_module_session("analytics_module", "analytics_db")
    
    # 3. Another module's datasource
    orders_db = await module_registry.get_module_session("order_module", "main_db")
    
    # 4. Another module's settings
    payment_api_key = module_registry.get_module_setting("payment_module", "api_key")
    
    # Use them together
    user = await shared_db.execute(...)
    orders = await orders_db.execute(...)
    await own_db.execute(...)
    
    return {"status": "success"}
```

---

## 🚀 Setup Checklist

- [ ] Add auto-registration to your module's `__init__.py`:
  ```python
  from pathlib import Path
  from job_server_core.module_registry import auto_register_module
  
  auto_register_module("my_module", Path(__file__).parent.parent)
  ```

- [ ] Define shared datasources in root `settings.toml`:
  ```toml
  [job_server.datasources.shared_db]
  provider = "pgsql"
  url = "postgresql+asyncpg://..."
  ```

- [ ] Define module-specific datasources in `modules/my-module/settings.toml`:
  ```toml
  [datasources.main_db]
  provider = "pgsql"
  url = "postgresql+asyncpg://..."
  ```

---

## 🔍 Debugging Commands

```python
# List all modules
from job_server_core.framework import module_registry
print(module_registry.list_modules())

# See all datasources
print(module_registry.get_all_datasources())

# Check specific module
print(module_registry.list_module_datasources("my_module"))
print(module_registry.get_module_config("my_module"))
```

---

## ⚠️ Best Practices

1. **Use shared datasources for common data** (users, auth, etc.)
2. **Use module datasources for isolated domain data**
3. **Document cross-module dependencies in your README**
4. **Handle missing modules gracefully** with try/except
5. **Keep transactions within single modules when possible**

See full guide: [`docs/CROSS_MODULE_COMMUNICATION.md`](docs/CROSS_MODULE_COMMUNICATION.md)
