import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime
import importlib.metadata
import importlib
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST, REGISTRY
from starlette.responses import Response

from job_server_core.config import settings
from job_server_core.celery_app import celery_app

app = FastAPI(
    title="Phoenix Job Server API",
    description="REST API for Phoenix Job Server Framework",
    version="0.1.0"
)

# ==================== AUTO-DISCOVER API ROUTERS ====================

def discover_api_routers():
    """Auto-discover and register API routers from installed modules"""
    print("--- Discovering Phoenix API Modules ---")
    
    try:
        eps = importlib.metadata.entry_points()
        if hasattr(eps, 'select'):
            api_eps = list(eps.select(group="job_server.api"))
        else:
            api_eps = list(eps.get("job_server.api", []))
        
        for entry in api_eps:
            try:
                print(f"Loading API router: {entry.name} from {entry.value}")
                router_module = importlib.import_module(entry.value)
                
                if hasattr(router_module, 'router'):
                    app.include_router(router_module.router)
                    print(f"  ✓ Registered router: {entry.name}")
                else:
                    print(f"  ✗ No 'router' found in {entry.value}")
            except Exception as e:
                print(f"  ✗ Error loading {entry.name}: {e}")
    
    except Exception as e:
        print(f"Error during API router discovery: {e}")

# Auto-discover routers on startup
discover_api_routers()

# ==================== Models ====================

class JobTriggerRequest(BaseModel):
    task_name: str
    args: List[Any] = []
    kwargs: Dict[str, Any] = {}

class JobTriggerResponse(BaseModel):
    task_id: str
    task_name: str
    status: str

class JobStatusResponse(BaseModel):
    task_id: str
    status: str
    result: Optional[Any] = None
    error: Optional[str] = None

class RegisteredTask(BaseModel):
    name: str
    module: str

# ==================== Core Endpoints ====================

@app.get("/")
def read_root():
    # List registered modules dynamically
    modules = []
    for route in app.routes:
        if hasattr(route, 'path') and route.path.startswith('/') and route.path != '/':
            prefix = route.path.split('/')[1] if '/' in route.path[1:] else route.path[1:]
            if prefix and prefix not in [m['prefix'] for m in modules]:
                modules.append({"prefix": f"/{prefix}"})
    
    return {
        "message": "Phoenix Job Server API is running.",
        "version": "0.1.0",
        "docs": "/docs",
        "modules": modules
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "celery_broker": settings.celery.broker_url
    }

@app.get("/config")
def get_config():
    return {
        "api": settings.api.model_dump(),
        "celery": settings.celery.model_dump(),
        "datasources": {k: v.model_dump() for k, v in settings.datasources.items()},
        "custom": settings.custom
    }

@app.get("/tasks", response_model=List[RegisteredTask])
def list_tasks():
    tasks = []
    try:
        i = celery_app.control.inspect()
        registered = i.registered()
        if registered:
            for worker, task_list in registered.items():
                for task_name in task_list:
                    if not task_name.startswith('celery.'):
                        tasks.append({
                            "name": task_name,
                            "module": task_name.rsplit('.', 1)[0] if '.' in task_name else "unknown"
                        })
    except Exception as e:
        print(f"Error getting tasks: {e}")
    
    if not tasks:
        for task_name in celery_app.tasks:
            if not task_name.startswith('celery.'):
                tasks.append({"name": task_name, "module": "registered"})
    return tasks

@app.post("/jobs/trigger", response_model=JobTriggerResponse)
def trigger_job(request: JobTriggerRequest):
    if request.task_name not in celery_app.tasks:
        raise HTTPException(status_code=404, detail=f"Task not found: {request.task_name}")
    task = celery_app.tasks[request.task_name]
    async_result = task.apply_async(args=request.args, kwargs=request.kwargs)
    return {"task_id": async_result.id, "task_name": request.task_name, "status": "submitted"}

@app.get("/jobs/{task_id}/status", response_model=JobStatusResponse)
def get_job_status(task_id: str):
    from celery.result import AsyncResult
    result = AsyncResult(task_id, app=celery_app)
    response = {"task_id": task_id, "status": result.status, "result": None, "error": None}
    if result.ready():
        if result.successful():
            response["result"] = result.result
        elif result.failed():
            response["error"] = str(result.info)
    return response

@app.get("/jobs/{task_id}/result")
def get_job_result(task_id: str, timeout: int = 10):
    from celery.result import AsyncResult
    result = AsyncResult(task_id, app=celery_app)
    try:
        job_result = result.get(timeout=timeout)
        return {"task_id": task_id, "status": "completed", "result": job_result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/jobs/{task_id}")
def cancel_job(task_id: str):
    from celery.result import AsyncResult
    AsyncResult(task_id, app=celery_app).revoke(terminate=True)
    return {"task_id": task_id, "status": "cancelled"}

@app.get("/workers")
def list_workers():
    i = celery_app.control.inspect()
    return {"stats": i.stats(), "active_tasks": i.active()}

@app.get("/modules")
def list_job_modules():
    """List all registered job modules"""
    modules = []
    eps = importlib.metadata.entry_points()
    if hasattr(eps, 'select'):
        job_eps = list(eps.select(group="job_server.jobs"))
    else:
        job_eps = list(eps.get("job_server.jobs", []))
    for ep in job_eps:
        modules.append({"name": ep.name, "module": ep.value})
    return {"modules": modules}

@app.get("/registry/modules")
def list_registered_modules():
    """List all modules registered in the module registry"""
    from job_server_core.framework import module_registry

    modules = module_registry.list_modules()
    datasource_map = module_registry.get_all_datasources()

    detailed_modules = []
    for module_name in modules:
        try:
            config = module_registry.get_module_config(module_name)
            detailed_modules.append({
                "name": module_name,
                "datasources": datasource_map.get(module_name, []),
                "custom_settings": config.get("custom", {}),
                "has_datasources": len(datasource_map.get(module_name, [])) > 0
            })
        except Exception as e:
            detailed_modules.append({
                "name": module_name,
                "error": str(e)
            })
    return {
        "total_modules": len(modules),
        "modules": detailed_modules,
        "datasource_map": datasource_map
    }

@app.get("/registry/datasources")
def list_all_datasources():
    """List all datasources from all modules and shared framework"""
    from job_server_core.framework import module_registry

    # Module datasources
    module_datasources = module_registry.get_all_datasources()

    # Shared framework datasources
    shared_datasources = list(settings.datasources.keys())

    return {
        "shared_datasources": shared_datasources,
        "module_datasources": module_datasources,
        "total_shared": len(shared_datasources),
        "total_modules": len(module_datasources)
    }

@app.get("/metrics")
def metrics():
    return Response(content=generate_latest(REGISTRY), media_type=CONTENT_TYPE_LATEST)

@app.get("/job-metrics")
def job_metrics():
    try:
        from job_server_core.jobs.monitored_job import (
            job_execution_counter, job_duration_histogram,
            job_error_counter, active_jobs_gauge, consecutive_failures_gauge
        )
        return {
            "active_jobs": {str(k): v for k, v in active_jobs_gauge._metrics.items()} if hasattr(active_jobs_gauge, '_metrics') else {},
            "executions": {str(k): v for k, v in job_execution_counter._metrics.items()} if hasattr(job_execution_counter, '_metrics') else {},
            "errors": {str(k): v for k, v in job_error_counter._metrics.items()} if hasattr(job_error_counter, '_metrics') else {},
            "consecutive_failures": {str(k): v for k, v in consecutive_failures_gauge._metrics.items()} if hasattr(consecutive_failures_gauge, '_metrics') else {}
        }
    except ImportError:
        return {"message": "Monitoring metrics not available"}

def start():
    uvicorn.run("job_server_api.main:app", host=settings.api.host, port=settings.api.port, reload=True)

if __name__ == "__main__":
    start()
