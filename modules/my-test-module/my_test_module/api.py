"""API routes for my-test-module module"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from job_server_core.framework import module_registry

router = APIRouter(prefix="/my_test_module", tags=["my-test-module"])


class JobRequest(BaseModel):
    name: str = "World"


@router.get("/")
def module_info():
    """Get module information"""
    try:
        datasources = module_registry.list_module_datasources("my_test_module")
        config = module_registry.get_module_config("my_test_module")
        
        return {
            "module": "my-test-module",
            "version": "0.1.0",
            "datasources": datasources,
            "has_datasources": len(datasources) > 0
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/jobs/hello")
async def trigger_hello_job(request: JobRequest):
    """Trigger the hello job"""
    from my_test_module.jobs import hello_job
    
    result = hello_job.delay(name=request.name)
    return {
        "task_id": result.id,
        "status": "submitted"
    }
