"""Integration tests for full workflow"""
from job_server_core.testing.harness import JobRunner
from my_reporting_jobs.jobs import my_first_job


def test_job_discovery_and_execution():
    """Test that jobs are discovered and can be executed"""
    from job_server_core.worker import discover_job_modules

    # Test discovery
    modules = discover_job_modules()
    assert "my_reporting_jobs.jobs" in modules

    # Test execution
    runner = JobRunner()
    result = runner.run_job_in_process(
        "my_reporting_jobs.jobs.my_first_job",
        name="Integration"
    )
    assert "Integration" in result
    print("✅ Integration tests passed")


if __name__ == "__main__":
    test_job_discovery_and_execution()