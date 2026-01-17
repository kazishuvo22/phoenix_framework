import requests
import time

BASE_URL = "http://localhost:8000"

# Health check
response = requests.get(f"{BASE_URL}/health")
print("Health:", response.json())

# List tasks
response = requests.get(f"{BASE_URL}/tasks")
print("\nRegistered tasks:", response.json())

# Trigger a job
response = requests.post(
    f"{BASE_URL}/jobs/trigger",
    json={
        "task_name": "my_first_job",
        "kwargs": {"name": "API Test User"}
    }
)
result = response.json()
print(f"\nJob triggered: {result}")

task_id = result["task_id"]

# Check status
time.sleep(1)
response = requests.get(f"{BASE_URL}/jobs/{task_id}/status")
print(f"\nJob status: {response.json()}")

# Get result
response = requests.get(f"{BASE_URL}/jobs/{task_id}/result")
print(f"\nJob result: {response.json()}")