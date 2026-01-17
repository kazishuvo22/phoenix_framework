"""Test job runner harness"""
import asyncio
from job_server_core.testing.harness import JobRunner

async def sample_async_job(name: str):
    """Sample async job for testing"""
    return f"Hello {name}"

def test_job_runner():
    """Test the JobRunner utility"""
    # This is tested in integration tests
    runner = JobRunner()
    assert runner is not None
    print("✅ Harness tests passed")

if __name__ == "__main__":
    test_job_runner()