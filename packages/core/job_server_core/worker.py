import importlib.metadata
import sys
import os
from .celery_app import celery_app

def discover_job_modules():
    """
    CRITICAL: This function finds and imports all modules that have registered
    themselves as 'job_server.jobs' plugins via entry_points.
    This is the heart of the plugin system.

    Supports filtering modules via PHOENIX_WORKER_MODULES environment variable.
    """
    print("--- Discovering Phoenix Job Modules ---")

    # Check if we should filter modules
    filter_modules = os.getenv("PHOENIX_WORKER_MODULES")
    allowed_modules = None

    if filter_modules:
        allowed_modules = set(m.strip() for m in filter_modules.split(","))
        print(f"🔍 Filtering for modules: {', '.join(allowed_modules)}")

    discovered_modules = []
    try:
        # Get all entry points
        all_entry_points = importlib.metadata.entry_points()
        
        # Use select method for compatibility
        if hasattr(all_entry_points, 'select'):
            entry_points = all_entry_points.select(group="job_server.jobs")
        else:
            # Fallback for newer Python versions
            entry_points = importlib.metadata.entry_points(group="job_server.jobs")
        
        for entry in entry_points:
            # Filter modules if specified
            if allowed_modules and entry.name not in allowed_modules:
                print(f"  ✗ Skipping '{entry.name}' (not in filter)")
                continue
            print(f"  ✓ Loading '{entry.name}' from '{entry.value}'...")
            entry.load()  # This imports the module, registering its Celery tasks.
            discovered_modules.append(entry.value)
            
    except Exception as e:
        print(f"Error during job module discovery: {e}")
        import traceback
        traceback.print_exc()
    
    if not discovered_modules:
        if allowed_modules:
            print(f"⚠️  No matching job modules found for filter: {', '.join(allowed_modules)}")
            print("    Available modules can be listed with: job-server list-modules")
        else:
            print("⚠️  No job modules found. Make sure your job packages are installed with 'pip install -e .'")
    else:
        print(f"✓ Loaded {len(discovered_modules)} job module(s)")
    
    return discovered_modules

def initialize_worker():
    """Initialize the worker by discovering and loading all job modules."""
    # Update Celery config from environment variables BEFORE loading jobs
    from .config import settings
    
    # Override broker URL from environment or settings
    broker_url = os.getenv('CELERY_BROKER_URL') or \
                 os.getenv('JOB_SERVER__CELERY__BROKER_URL') or \
                 settings.celery.broker_url
    
    result_backend = os.getenv('CELERY_RESULT_BACKEND') or \
                     os.getenv('JOB_SERVER__CELERY__RESULT_BACKEND') or \
                     settings.celery.result_backend
    
    print(f"Celery Broker: {broker_url}")
    print(f"Celery Result Backend: {result_backend}")
    
    celery_app.conf.broker_url = broker_url
    celery_app.conf.result_backend = result_backend
    
    # Discover and load job modules
    discovered_modules = discover_job_modules()
    
    # Update Celery app to include discovered modules
    if discovered_modules:
        celery_app.conf.imports = discovered_modules
    
    return celery_app
