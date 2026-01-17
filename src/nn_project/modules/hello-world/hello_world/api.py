"""API routes for hello-world module"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from job_server_core.framework import module_registry

router = APIRouter(prefix="/hello_world", tags=["hello-world"])


class JobRequest(BaseModel):
    name: str = "World"


@router.get("/")
def module_info():
    """Get module information"""
    try:
        datasources = module_registry.list_module_datasources("hello_world")
        config = module_registry.get_module_config("hello_world")
        
        return {
            "module": "hello-world",
            "version": "0.1.0",
            "datasources": datasources,
            "has_datasources": len(datasources) > 0
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/jobs/hello")
async def trigger_hello_job(request: JobRequest):
    """Trigger the hello job"""
    from hello_world.jobs import hello_job
    
    result = hello_job.delay(name=request.name)
    return {
        "task_id": result.id,
        "status": "submitted"
    }
