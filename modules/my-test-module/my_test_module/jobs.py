"""Jobs for my-test-module module"""

from job_server_core.jobs.monitored_job import MonitoredJob
from job_server_core.celery_app import celery_app
from job_server_core.framework import module_registry


@celery_app.task(bind=True, base=MonitoredJob, name="my_test_module.hello")
async def hello_job(self, name: str = "World"):
    """
    Example job for my-test-module module.
    
    This demonstrates:
    - Basic job structure
    - Async support
    - Monitored job (with metrics)
    """
    return {"message": f"Hello, {name} from my-test-module!"}


@celery_app.task(bind=True, base=MonitoredJob, name="my_test_module.example_cross_module")
async def example_cross_module_job(self):
    """
    Example: Accessing other modules' datasources and settings.
    
    Uncomment and modify as needed:
    """
    # Access own module's datasource
    # own_db = await module_registry.get_module_session("my_test_module", "main_db")
    
    # Access another module's datasource
    # other_db = await module_registry.get_module_session("other_module", "main_db")
    
    # Access another module's settings
    # api_key = module_registry.get_module_setting("other_module", "api_key")
    
    return {"status": "example"}
