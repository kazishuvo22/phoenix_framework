# 🔗 Cross-Module Communication Guide

## Overview

Phoenix Framework now supports three tiers of datasource access:

1. **Shared Datasources** (Root level) - Accessible by all modules
2. **Module-Specific Datasources** - Each module manages its own
3. **Cross-Module Access** - Modules can access each other's datasources

---

## 📦 Architecture

### Tier 1: Shared Framework Datasources

Defined in root `settings.toml`:

```toml
# settings.toml
[job_server.datasources]
  [job_server.datasources.shared_users_db]
  provider = "pgsql"
  url = "postgresql+asyncpg://phoenix:phoenix_password@localhost/users_db"
```

**Access via:**
```python
from job_server_core.framework import datasource_manager

session = await datasource_manager.get_session("shared_users_db")
```

---

### Tier 2: Module-Specific Datasources

Each module has its own `settings.toml`:

```toml
# modules/my-module/settings.toml
[datasources.main_db]
provider = "pgsql"
url = "postgresql+asyncpg://phoenix:phoenix_password@localhost/my_module_db"

[custom]
my_api_key = "secret123"
```

**Access within the same module:**
```python
from job_server_core.module_registry import module_registry

session = await module_registry.get_module_session("my_module", "main_db")
```

---

### Tier 3: Cross-Module Access

**Module A can access Module B's datasource:**

```python
from job_server_core.module_registry import module_registry

# Access another module's database
other_module_session = await module_registry.get_module_session(
    module_name="my_module",      # The module that owns the datasource
    datasource_name="main_db"     # The datasource name in that module
)

# Access another module's settings
api_key = module_registry.get_module_setting(
    module_name="my_module",
    key="my_api_key",
    default="not_found"
)
```

---

## 🚀 Quick Start Example

### 1. Module Registration (Automatic)

Add to your module's `__init__.py`:

```python
# modules/my-module/my_module/__init__.py
from pathlib import Path
from job_server_core.module_registry import auto_register_module

__version__ = "0.1.0"

# This auto-registers your module when imported
auto_register_module("my_module", Path(__file__).parent.parent)
```

### 2. Cross-Module Job Example

```python
# modules/analytics/analytics_module/jobs.py
from job_server_core.jobs.monitored_job import MonitoredJob
from job_server_core.celery_app import celery_app
from job_server_core.framework import module_registry

@celery_app.task(bind=True, base=MonitoredJob)
async def analyze_user_orders(self, user_id: int):
    # Step 1: Get user data from user-module
    user_db = await module_registry.get_module_session(
        "user_module", "main_db"
    )
    user = await user_db.execute(
        select(User).where(User.id == user_id)
    )
    
    # Step 2: Get orders from order-module
    order_db = await module_registry.get_module_session(
        "order_module", "main_db"
    )
    orders = await order_db.execute(
        select(Order).where(Order.user_id == user_id)
    )
    
    # Step 3: Store analytics in own database
    analytics_db = await module_registry.get_module_session(
        "analytics_module", "analytics_db"
    )
    await analytics_db.execute(
        insert(Analytics).values(
            user_id=user_id,
            order_count=len(orders),
            analysis_date=datetime.utcnow()
        )
    )
    await analytics_db.commit()
    
    return {"user_id": user_id, "orders_analyzed": len(orders)}
```

---

## 📋 API Reference

### Module Registry Methods

#### `module_registry.get_module_session(module_name, datasource_name)`
Get a database session from another module's datasource.

**Parameters:**
- `module_name` (str): Name of the module
- `datasource_name` (str): Name of the datasource in that module

**Returns:** Database session object

**Raises:** `ValueError` if module or datasource not found

---

#### `module_registry.get_module_setting(module_name, key, default=None)`
Get a custom setting from another module's configuration.

**Parameters:**
- `module_name` (str): Name of the module
- `key` (str): Setting key from `[custom]` section
- `default` (any): Default value if not found

**Returns:** Setting value or default

---

#### `module_registry.list_modules()`
List all registered modules.

**Returns:** List of module names

---

#### `module_registry.list_module_datasources(module_name)`
List all datasources available in a module.

**Parameters:**
- `module_name` (str): Name of the module

**Returns:** List of datasource names

---

#### `module_registry.get_all_datasources()`
Get a complete map of all modules and their datasources.

**Returns:** Dictionary mapping module names to lists of datasource names

---

## 🎯 Use Cases

### Use Case 1: Multi-Module Workflow

```python
@celery_app.task(bind=True, base=MonitoredJob)
async def order_fulfillment_workflow(self, order_id: str):
    # 1. Get order details
    order_db = await module_registry.get_module_session("order_module", "main_db")
    order = await fetch_order(order_db, order_id)
    
    # 2. Check inventory
    inventory_db = await module_registry.get_module_session("inventory_module", "main_db")
    available = await check_inventory(inventory_db, order.items)
    
    # 3. Process payment
    payment_db = await module_registry.get_module_session("payment_module", "main_db")
    payment = await process_payment(payment_db, order.amount)
    
    # 4. Update shipping
    shipping_db = await module_registry.get_module_session("shipping_module", "main_db")
    await create_shipment(shipping_db, order_id)
    
    return {"order_id": order_id, "status": "fulfilled"}
```

### Use Case 2: Shared Configuration

```python
@celery_app.task(bind=True, base=MonitoredJob)
async def send_notification(self, user_id: int, message: str):
    # Get email service credentials from notification module
    smtp_host = module_registry.get_module_setting("notification_module", "smtp_host")
    smtp_port = module_registry.get_module_setting("notification_module", "smtp_port")
    api_key = module_registry.get_module_setting("notification_module", "api_key")
    
    # Get user email from user module
    user_db = await module_registry.get_module_session("user_module", "main_db")
    user = await user_db.execute(select(User).where(User.id == user_id))
    
    # Send email using shared config
    send_email(user.email, message, smtp_host, smtp_port, api_key)
```

### Use Case 3: Reporting Across Modules

```python
@celery_app.task(bind=True, base=MonitoredJob)
async def generate_daily_report(self):
    report_data = {}
    
    # Aggregate data from multiple modules
    modules_to_query = [
        ("sales_module", "main_db", "sales"),
        ("inventory_module", "main_db", "inventory"),
        ("customer_module", "main_db", "customers"),
    ]
    
    for module_name, datasource, section in modules_to_query:
        session = await module_registry.get_module_session(module_name, datasource)
        # Query module-specific data
        data = await get_module_metrics(session)
        report_data[section] = data
    
    # Store report in reporting module's database
    report_db = await module_registry.get_module_session("reporting_module", "reports_db")
    await store_report(report_db, report_data)
    
    return report_data
```

---

## ⚠️ Best Practices

### 1. **Minimize Cross-Module Database Access**
- Prefer API calls or message passing for loose coupling
- Direct database access creates tight coupling

### 2. **Use Shared Datasources for Common Data**
- User authentication/authorization → Shared datasource
- Module-specific business logic → Module datasource

### 3. **Document Module Dependencies**
- If your module accesses others, document it in your module's README
- Use semantic versioning for breaking changes

### 4. **Handle Missing Modules Gracefully**
```python
try:
    session = await module_registry.get_module_session("optional_module", "main_db")
except ValueError:
    # Module not installed, use fallback
    session = await datasource_manager.get_session("shared_db")
```

### 5. **Transaction Boundaries**
```python
# Be careful with transactions across modules
async with user_db.begin():  # Transaction in user module
    await user_db.execute(...)
    
    # Separate transaction in order module
    async with order_db.begin():
        await order_db.execute(...)
```

---

## 🔍 Debugging

### List All Registered Modules
```python
from job_server_core.framework import module_registry

print(module_registry.list_modules())
# Output: ['my_module', 'my_test_module', 'analytics_module']
```

### Check Module Datasources
```python
datasources = module_registry.get_all_datasources()
print(datasources)
# Output: {
#   'my_module': ['main_db', 'cache_db'],
#   'my_test_module': ['main_db'],
#   'analytics_module': ['analytics_db', 'warehouse_db']
# }
```

### Verify Module Settings
```python
config = module_registry.get_module_config("my_module")
print(config)
# Output: {
#   'datasources': {...},
#   'custom': {'my_api_key': '...', ...}
# }
```

---

## 📊 Example: Full Module Structure

```
modules/analytics-module/
├── analytics_module/
│   ├── __init__.py          # Auto-registration here
│   ├── jobs.py              # Jobs that access other modules
│   ├── api.py               # API endpoints
│   └── models.py
├── settings.toml            # Module-specific config
└── pyproject.toml

# analytics_module/__init__.py
from pathlib import Path
from job_server_core.module_registry import auto_register_module

__version__ = "0.1.0"
auto_register_module("analytics_module", Path(__file__).parent.parent)

# analytics_module/jobs.py
from job_server_core.framework import module_registry

@celery_app.task(bind=True, base=MonitoredJob)
async def analyze_data(self, entity_id: str):
    # Access other module's data
    source_db = await module_registry.get_module_session("source_module", "main_db")
    data = await source_db.execute(...)
    
    # Store in own database
    analytics_db = await module_registry.get_module_session("analytics_module", "analytics_db")
    await analytics_db.execute(...)
```

---

## 🚀 Migration from Old Pattern

**Old (Isolated):**
```python
from job_server_core.framework import datasource_manager

session = await datasource_manager.get_session("main_db")  # Only own datasources
```

**New (Cross-Module):**
```python
from job_server_core.framework import module_registry, datasource_manager

# Shared datasources (framework level)
shared_session = await datasource_manager.get_session("shared_users_db")

# Own module's datasources
own_session = await module_registry.get_module_session("my_module", "main_db")

# Other module's datasources
other_session = await module_registry.get_module_session("other_module", "main_db")
```

---

## 📚 Additional Resources

- See `modules/my-test-module/my_test_module/cross_module_example.py` for working examples
- Check `packages/core/job_server_core/module_registry.py` for implementation details
- Root `settings.toml` for shared datasource configuration

---

**Happy cross-module coding! 🔥**
