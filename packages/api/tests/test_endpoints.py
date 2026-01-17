"""Test API endpoints"""
from job_server_api.main import app
from fastapi.testclient import TestClient

def test_root_endpoint():
    """Test root endpoint"""
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert "Phoenix Job Server API" in response.json()["message"]
    print("✅ API tests passed")

if __name__ == "__main__":
    test_root_endpoint()