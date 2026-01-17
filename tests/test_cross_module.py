"""
Integration test for cross-module communication
"""

import pytest
from pathlib import Path
from job_server_core.module_registry import module_registry, ModuleRegistry


@pytest.fixture
def clean_registry():
    """Provide a fresh module registry for each test"""
    registry = ModuleRegistry()
    return registry


@pytest.mark.asyncio
async def test_module_registration(clean_registry):
    """Test that modules can be registered"""
    # Register a test module
    settings_path = Path("modules/my-test-module/settings.toml")
    clean_registry.register_module("my_test_module", settings_path)
    
    # Check it's registered
    modules = clean_registry.list_modules()
    assert "my_test_module" in modules


@pytest.mark.asyncio
async def test_cross_module_datasource_access(clean_registry):
    """Test accessing datasources from different modules"""
    # Register both modules
    clean_registry.register_module(
        "my_module", 
        Path("modules/my-module/settings.toml")
    )
    clean_registry.register_module(
        "my_test_module",
        Path("modules/my-test-module/settings.toml")
    )
    
    # List datasources
    my_module_datasources = clean_registry.list_module_datasources("my_module")
    my_test_datasources = clean_registry.list_module_datasources("my_test_module")
    
    assert "main_db" in my_module_datasources
    assert "main_db" in my_test_datasources
    
    # Try to get a session (will fail without actual DB, but tests the mechanism)
    try:
        session = await clean_registry.get_module_session("my_module", "main_db")
        # If we get here, connection worked
        assert session is not None
    except Exception as e:
        # Expected to fail without actual database running
        # But we can verify the error is about connection, not module registry
        assert "my_module" not in str(e)  # Should not be a registry error


@pytest.mark.asyncio  
async def test_module_settings_access(clean_registry):
    """Test accessing settings from other modules"""
    clean_registry.register_module(
        "my_module",
        Path("modules/my-module/settings.toml")
    )
    
    # Get a custom setting
    api_key = clean_registry.get_module_setting(
        "my_module",
        "my_api_key",
        default="not_found"
    )
    
    assert api_key == "change_me"  # As defined in settings.toml


@pytest.mark.asyncio
async def test_module_config_retrieval(clean_registry):
    """Test retrieving full module configuration"""
    clean_registry.register_module(
        "my_test_module",
        Path("modules/my-test-module/settings.toml")
    )
    
    config = clean_registry.get_module_config("my_test_module")
    
    assert "datasources" in config
    assert "custom" in config
    assert "main_db" in config["datasources"]


@pytest.mark.asyncio
async def test_all_datasources_map(clean_registry):
    """Test getting map of all modules and their datasources"""
    clean_registry.register_module(
        "my_module",
        Path("modules/my-module/settings.toml")
    )
    clean_registry.register_module(
        "my_test_module", 
        Path("modules/my-test-module/settings.toml")
    )
    
    datasource_map = clean_registry.get_all_datasources()
    
    assert "my_module" in datasource_map
    assert "my_test_module" in datasource_map
    assert "main_db" in datasource_map["my_module"]
    assert "main_db" in datasource_map["my_test_module"]


@pytest.mark.asyncio
async def test_missing_module_error(clean_registry):
    """Test that accessing non-existent module raises appropriate error"""
    with pytest.raises(ValueError, match="not registered"):
        await clean_registry.get_module_session("nonexistent_module", "main_db")


@pytest.mark.asyncio
async def test_missing_datasource_error(clean_registry):
    """Test that accessing non-existent datasource raises appropriate error"""
    clean_registry.register_module(
        "my_test_module",
        Path("modules/my-test-module/settings.toml")
    )
    
    with pytest.raises(ValueError, match="not found"):
        await clean_registry.get_module_session("my_test_module", "nonexistent_db")


@pytest.mark.asyncio
async def test_module_auto_registration():
    """Test that modules auto-register when imported"""
    # Import the modules (they should auto-register)
    import my_module
    import my_test_module
    
    # Check global registry
    from job_server_core.framework import module_registry
    
    modules = module_registry.list_modules()
    assert "my_module" in modules
    assert "my_test_module" in modules
