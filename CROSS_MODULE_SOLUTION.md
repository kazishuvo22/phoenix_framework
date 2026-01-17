# ✅ IMPLEMENTATION COMPLETE: Cross-Module Communication

## 🎉 Your Concern Has Been Addressed!

**Original Problem**: "How to share data between modules when each module has its own settings and database connection?"

**Solution Implemented**: Three-tier datasource architecture with automatic module registration and cross-module access.

---

## 📊 What You Now Have

### 1. **Three Tiers of Datasource Access**

#### **Tier 1: Shared Framework Datasources** 
For data ALL modules need to access (users, authentication, etc.)

```toml
# settings.toml (root)
[job_server.datasources.shared_users_db]
provider = "pgsql"
url = "postgresql+asyncpg://phoenix:phoenix_password@localhost/shared_db"
```

```python
from job_server_core.framework import datasource_manager
session = await datasource_manager.get_session("shared_users_db")
```

#### **Tier 2: Module-Specific Datasources**
Each module keeps its own isolated database

```toml
# modules/my-module/settings.toml
[datasources.main_db]
provider = "pgsql"
url = "postgresql+asyncpg://phoenix:phoenix_password@localhost/my_module_db"
```

```python
from job_server_core.module_registry import module_registry
session = await module_registry.get_module_session("my_module", "main_db")
```

#### **Tier 3: Cross-Module Access**
Modules can access each other's datasources and settings

```python
from job_server_core.module_registry import module_registry

# Access another module's database
other_db = await module_registry.get_module_session("other_module", "main_db")

# Access another module's settings
api_key = module_registry.get_module_setting("other_module", "api_key")
```

---

## 🛠️ What Was Created

### **Core Implementation**
✅ `packages/core/job_server_core/module_registry.py` - Registry system  
✅ `packages/core/job_server_core/framework.py` - Updated to expose registry  
✅ `settings.toml` - Root configuration for shared datasources

### **Module Updates**
✅ `modules/my-module/my_module/__init__.py` - Auto-registration added  
✅ `modules/my-test-module/my_test_module/__init__.py` - Auto-registration added  
✅ `modules/my-test-module/my_test_module/cross_module_example.py` - Working examples

### **API Integration**
✅ `packages/api/job_server_api/main.py` - Added registry endpoints:
- `GET /registry/modules` - List all modules
- `GET /registry/datasources` - Show all datasources

### **Documentation**
✅ `docs/CROSS_MODULE_COMMUNICATION.md` - Complete guide  
✅ `docs/QUICK_REFERENCE_CROSS_MODULE.md` - Quick reference  
✅ `docs/IMPLEMENTATION_SUMMARY.md` - Implementation details  
✅ `docs/ARCHITECTURE_DIAGRAM.txt` - Visual architecture  

### **Testing**
✅ `tests/test_cross_module.py` - Comprehensive test suite

---

## 🚀 How to Test It

### 1. **Start the Services**

```bash
# Terminal 1: Start Redis
docker run -d -p 6379:6379 redis:alpine

# Terminal 2: Start Worker
job-server worker

# Terminal 3: Start API
job-server api
```

### 2. **Test via API**

```bash
# List all registered modules
curl http://localhost:8000/registry/modules | jq

# Expected output:
{
  "total_modules": 2,
  "modules": [
    {
      "name": "my_module",
      "datasources": ["main_db"],
      "custom_settings": {"my_api_key": "change_me"},
      "has_datasources": true
    },
    {
      "name": "my_test_module",
      "datasources": ["main_db"],
      "custom_settings": {"my_api_key": "change_me"},
      "has_datasources": true
    }
  ]
}

# List all datasources
curl http://localhost:8000/registry/datasources | jq

# Expected output:
{
  "shared_datasources": [],
  "module_datasources": {
    "my_module": ["main_db"],
    "my_test_module": ["main_db"]
  }
}
```

### 3. **Test Cross-Module Job**

```python
# In Python REPL or script
from my_test_module.cross_module_example import cross_module_job

# Trigger the job
result = cross_module_job.delay(user_id=123)

# Get results
print(result.get(timeout=10))

# Expected output:
{
  "status": "success",
  "user_id": 123,
  "available_modules": ["my_module", "my_test_module"],
  "datasource_map": {
    "my_module": ["main_db"],
    "my_test_module": ["main_db"]
  },
  "my_module_api_key": "change_me"
}
```

### 4. **Run Tests**

```bash
# Install test dependencies
uv pip install -e ".[test]"

# Run cross-module tests
pytest tests/test_cross_module.py -v

# Run all tests
pytest tests/ -v
```

---

## 📝 Example: Real-World Usage

Here's how you can now build cross-module workflows:

```python
from job_server_core.jobs.monitored_job import MonitoredJob
from job_server_core.celery_app import celery_app
from job_server_core.framework import datasource_manager, module_registry

@celery_app.task(bind=True, base=MonitoredJob)
async def user_order_analytics(self, user_id: int):
    """
    Example: Analytics job that needs data from multiple modules
    """
    
    # 1. Access shared user database (if you have one)
    # shared_db = await datasource_manager.get_session("shared_users_db")
    # user = await shared_db.execute(select(User).where(User.id == user_id))
    
    # 2. Get user data from user_module
    user_db = await module_registry.get_module_session("user_module", "main_db")
    # user = await user_db.execute(...)
    
    # 3. Get orders from order_module  
    order_db = await module_registry.get_module_session("order_module", "main_db")
    # orders = await order_db.execute(...)
    
    # 4. Store analytics in own module
    analytics_db = await module_registry.get_module_session("analytics_module", "analytics_db")
    # await analytics_db.execute(insert(Analytics).values(...))
    
    # 5. Get configuration from other module
    payment_gateway = module_registry.get_module_setting(
        "payment_module", 
        "gateway_url"
    )
    
    return {
        "user_id": user_id,
        "orders_analyzed": 10,
        "payment_gateway": payment_gateway
    }
```

---

## 🎯 Benefits You Get

### ✅ **Module Isolation**
- Each module has its own database
- No accidental data contamination
- Clear ownership boundaries

### ✅ **Data Sharing When Needed**
- Modules can access each other's data
- Coordinated workflows across modules
- Shared configuration access

### ✅ **Auto-Discovery**
- Modules self-register on import
- No central configuration needed
- Easy to add new modules

### ✅ **Debugging & Visibility**
- API endpoints show all modules
- List all datasources easily
- Inspect module configurations

### ✅ **Flexibility**
- Three tiers of access control
- Gradual migration path
- Works with existing modules

---

## ⚠️ Important Best Practices

### **DO ✅**
- Use shared datasources for common entities (users, auth)
- Use module datasources for domain-specific data
- Document cross-module dependencies in README
- Handle missing modules gracefully (try/except)

### **DON'T ❌**
- Randomly write to other modules' databases
- Create circular dependencies
- Bypass module APIs for complex operations
- Use distributed transactions across modules

---

## 🔍 Debugging Commands

```python
from job_server_core.framework import module_registry

# List all modules
print(module_registry.list_modules())
# Output: ['my_module', 'my_test_module']

# Get all datasources
print(module_registry.get_all_datasources())
# Output: {'my_module': ['main_db'], 'my_test_module': ['main_db']}

# Check specific module
print(module_registry.list_module_datasources("my_module"))
# Output: ['main_db']

# Get module config
print(module_registry.get_module_config("my_module"))
# Output: {'datasources': {...}, 'custom': {...}}
```

---

## 📚 Documentation Guide

1. **Quick Start**: `docs/QUICK_REFERENCE_CROSS_MODULE.md`
2. **Full Guide**: `docs/CROSS_MODULE_COMMUNICATION.md`
3. **Implementation**: `docs/IMPLEMENTATION_SUMMARY.md`
4. **Architecture**: `docs/ARCHITECTURE_DIAGRAM.txt`
5. **Examples**: `modules/my-test-module/my_test_module/cross_module_example.py`

---

## 🎊 What This Solves

### Your Original Concern:
> "How to share between module to module when all modules have own settings and database connection?"

### The Solution:
1. **Shared Tier**: Framework-level datasources for common data
2. **Module Tier**: Each module keeps its own isolated database
3. **Registry Tier**: Modules can discover and access each other when needed

### Example Workflow:
```
Order Module creates order
    ↓
Analytics Module detects new order (via cross-module access)
    ↓
Analytics Module reads from Order Module's DB
    ↓
Analytics Module writes to own Analytics DB
    ↓
Email Module reads Analytics (via cross-module access)
    ↓
Email Module sends notification
```

All modules stay isolated but can collaborate! 🎯

---

## ✅ Verification Checklist

- [ ] Run `job-server worker` - should see module registration logs
- [ ] Visit `http://localhost:8000/registry/modules` - should see modules listed
- [ ] Visit `http://localhost:8000/registry/datasources` - should see datasources
- [ ] Run `pytest tests/test_cross_module.py` - tests should pass
- [ ] Try the example job from `cross_module_example.py`

---

## 🚀 Next Steps

1. **Add shared datasources** to root `settings.toml` for common data
2. **Create cross-module workflows** using the examples as templates
3. **Document dependencies** in each module's README
4. **Build real workflows** that leverage multiple modules
5. **Monitor via API** using the registry endpoints

---

**Your Phoenix Framework now supports flexible cross-module communication! 🔥**

Questions? Check the docs or review the example code in `cross_module_example.py`
