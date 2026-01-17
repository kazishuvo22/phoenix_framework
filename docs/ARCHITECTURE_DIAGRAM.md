```
PHOENIX FRAMEWORK - CROSS-MODULE COMMUNICATION ARCHITECTURE
==============================================================

┌─────────────────────────────────────────────────────────────────────┐
│                         ROOT SETTINGS.TOML                          │
│                    (Shared Framework Config)                        │
│                                                                     │
│  [job_server.datasources]                                          │
│    [job_server.datasources.shared_users_db]  ← Shared by ALL      │
│    [job_server.datasources.shared_cache]        modules            │
│                                                                     │
│  Accessed via: datasource_manager.get_session("shared_users_db")   │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        FRAMEWORK CORE                               │
│                                                                     │
│  ┌─────────────────┐         ┌──────────────────────┐             │
│  │ datasource_     │         │  module_registry     │             │
│  │   manager       │         │                      │             │
│  │                 │         │  - Tracks modules    │             │
│  │ Manages shared  │         │  - Their datasources │             │
│  │  datasources    │         │  - Their settings    │             │
│  └─────────────────┘         └──────────────────────┘             │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                ┌───────────────────┼───────────────────┐
                ▼                   ▼                   ▼
    ┌───────────────────┐ ┌───────────────────┐ ┌───────────────────┐
    │   MODULE A        │ │   MODULE B        │ │   MODULE C        │
    │   (User Module)   │ │ (Order Module)    │ │ (Analytics)       │
    │                   │ │                   │ │                   │
    │ ┌───────────────┐ │ │ ┌───────────────┐ │ │ ┌───────────────┐ │
    │ │ settings.toml │ │ │ │ settings.toml │ │ │ │ settings.toml │ │
    │ │               │ │ │ │               │ │ │ │               │ │
    │ │ [datasources. │ │ │ │ [datasources. │ │ │ │ [datasources. │ │
    │ │    users_db]  │ │ │ │    orders_db] │ │ │ │    analytics] │ │
    │ │               │ │ │ │               │ │ │ │               │ │
    │ │ [custom]      │ │ │ │ [custom]      │ │ │ │ [custom]      │ │
    │ │  api_key=...  │ │ │ │  api_key=...  │ │ │ │  api_key=...  │ │
    │ └───────────────┘ │ │ └───────────────┘ │ │ └───────────────┘ │
    │                   │ │                   │ │                   │
    │ Auto-registers:   │ │ Auto-registers:   │ │ Auto-registers:   │
    │  ✓ Datasources    │ │  ✓ Datasources    │ │  ✓ Datasources    │
    │  ✓ Settings       │ │  ✓ Settings       │ │  ✓ Settings       │
    └───────────────────┘ └───────────────────┘ └───────────────────┘
            │                       │                       │
            └───────────────────────┴───────────────────────┘
                                    │
                        CROSS-MODULE ACCESS
                                    │
                                    ▼
    ┌─────────────────────────────────────────────────────────┐
    │          EXAMPLE: Multi-Module Job Workflow             │
    │                                                         │
    │  @celery_app.task(bind=True, base=MonitoredJob)        │
    │  async def analytics_workflow(self, user_id):          │
    │                                                         │
    │      # 1. Get user from Module A                       │
    │      user_db = await module_registry.get_module_       │
    │                      session("user_module", "users_db")│
    │      user = await user_db.execute(...)                 │
    │                                                         │
    │      # 2. Get orders from Module B                     │
    │      order_db = await module_registry.get_module_      │
    │                      session("order_module","orders_db")│
    │      orders = await order_db.execute(...)              │
    │                                                         │
    │      # 3. Store analytics in Module C                  │
    │      analytics_db = await module_registry.get_module_  │
    │                      session("analytics","analytics")  │
    │      await analytics_db.execute(...)                   │
    │                                                         │
    │      # 4. Access Module B's settings                   │
    │      api_key = module_registry.get_module_setting(     │
    │                      "order_module", "api_key")        │
    │                                                         │
    │      return {"user": user, "orders": orders}           │
    │                                                         │
    └─────────────────────────────────────────────────────────┘


REGISTRY API ENDPOINTS
======================

GET /registry/modules
─────────────────────
Returns all registered modules with their datasources and settings

Response:
{
  "total_modules": 3,
  "modules": [
    {
      "name": "user_module",
      "datasources": ["users_db"],
      "custom_settings": {"api_key": "..."},
      "has_datasources": true
    },
    ...
  ]
}


GET /registry/datasources  
─────────────────────────
Returns all datasources (shared + module-specific)

Response:
{
  "shared_datasources": ["shared_users_db", "shared_cache"],
  "module_datasources": {
    "user_module": ["users_db"],
    "order_module": ["orders_db"],
    "analytics": ["analytics"]
  }
}


ACCESS PATTERNS
===============

1. SHARED DATASOURCE (All modules can access)
   ──────────────────────────────────────────
   from job_server_core.framework import datasource_manager
   
   session = await datasource_manager.get_session("shared_users_db")


2. OWN MODULE DATASOURCE
   ─────────────────────
   from job_server_core.module_registry import module_registry
   
   session = await module_registry.get_module_session(
       "my_module", "main_db"
   )


3. OTHER MODULE DATASOURCE (Cross-module)
   ──────────────────────────────────────
   from job_server_core.module_registry import module_registry
   
   # Access datasource
   session = await module_registry.get_module_session(
       "other_module", "main_db"
   )
   
   # Access settings
   api_key = module_registry.get_module_setting(
       "other_module", "api_key"
   )


AUTO-REGISTRATION MECHANISM
===========================

modules/my-module/my_module/__init__.py:
────────────────────────────────────────
from pathlib import Path
from job_server_core.module_registry import auto_register_module

__version__ = "0.1.0"

# Auto-register this module when imported
auto_register_module("my_module", Path(__file__).parent.parent)

                     ▼
            Reads settings.toml
                     ▼
         Registers in module_registry
                     ▼
      Makes datasources accessible to other modules


BENEFITS
========

✅ Module Isolation: Each module has its own database
✅ Data Sharing: Modules can access each other's data when needed
✅ Configuration Sharing: Modules can read each other's settings
✅ Auto-Discovery: No central configuration needed
✅ Debugging: Easy to inspect via API endpoints
✅ Flexibility: Three tiers of datasource access


BEST PRACTICES
==============

✅ DO: Use shared datasources for common entities (users, auth)
✅ DO: Use module datasources for domain-specific data
✅ DO: Document cross-module dependencies
✅ DO: Handle missing modules gracefully (try/except)

❌ DON'T: Randomly write to other modules' databases
❌ DON'T: Create circular dependencies between modules
❌ DON'T: Bypass module APIs for complex operations
❌ DON'T: Use distributed transactions across modules
```
