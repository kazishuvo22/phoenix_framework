"""Test core configuration"""
from job_server_core.config import settings

def test_default_settings():
    """Test default configuration values"""
    assert settings.api.host == "127.0.0.1"
    assert settings.api.port == 8000
    assert "redis" in settings.celery.broker_url
    print("✅ Config tests passed")

if __name__ == "__main__":
    test_default_settings()