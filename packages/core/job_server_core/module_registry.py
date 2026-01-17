"""
Module Registry System for Phoenix Framework

Enables cross-module communication by:
1. Registering module settings and datasources
2. Providing access to other modules' datasources
3. Sharing configuration between modules
"""

import asyncio
from pathlib import Path
from typing import Dict, Any, Optional
import tomli

from job_server_core.config import DataSourceConfig
from job_server_core.datasources.manager import DataSourceManager


class ModuleRegistry:
    """Central registry for module datasources and settings"""
    
    def __init__(self):
        self._modules: Dict[str, Dict[str, Any]] = {}
        self._datasource_managers: Dict[str, DataSourceManager] = {}
        self._lock = asyncio.Lock()
    
    def register_module(self, name: str, settings_path: str | Path) -> None:
        """
        Register a module with its settings file
        
        Args:
            name: Module name (should match entry point name)
            settings_path: Path to the module's settings.toml file
        """
        settings_path = Path(settings_path)
        
        if not settings_path.exists():
            print(f"Warning: Settings file not found for module '{name}': {settings_path}")
            return
        
        try:
            with open(settings_path, "rb") as f:
                module_config = tomli.load(f)
            
            # Create dedicated datasource manager for this module
            if "datasources" in module_config:
                datasources = {
                    k: DataSourceConfig(**v) 
                    for k, v in module_config["datasources"].items()
                }
                self._datasource_managers[name] = DataSourceManager(datasources)
                print(f"✓ Registered module '{name}' with {len(datasources)} datasource(s)")
            
            # Store module configuration
            self._modules[name] = module_config
            
        except Exception as e:
            print(f"✗ Error registering module '{name}': {e}")
    
    async def get_module_session(self, module_name: str, datasource_name: str) -> Any:
        """
        Access another module's datasource session
        
        Args:
            module_name: Name of the module that owns the datasource
            datasource_name: Name of the datasource in that module
            
        Returns:
            Database session object
            
        Raises:
            ValueError: If module or datasource not found
        """
        if module_name not in self._datasource_managers:
            available = list(self._datasource_managers.keys())
            raise ValueError(
                f"Module '{module_name}' not registered or has no datasources. "
                f"Available modules: {available}"
            )
        
        try:
            return await self._datasource_managers[module_name].get_session(datasource_name)
        except ValueError as e:
            # Get available datasources for better error message
            manager = self._datasource_managers[module_name]
            available = list(manager._config.keys())
            raise ValueError(
                f"Datasource '{datasource_name}' not found in module '{module_name}'. "
                f"Available datasources: {available}"
            ) from e
    
    def get_module_setting(self, module_name: str, key: str, default: Any = None) -> Any:
        """
        Get a custom setting from another module
        
        Args:
            module_name: Name of the module
            key: Setting key to retrieve from [custom] section
            default: Default value if not found
            
        Returns:
            Setting value or default
        """
        if module_name not in self._modules:
            print(f"Warning: Module '{module_name}' not registered")
            return default
        
        return self._modules.get(module_name, {}).get("custom", {}).get(key, default)
    
    def get_module_config(self, module_name: str) -> Dict[str, Any]:
        """
        Get the full configuration for a module
        
        Args:
            module_name: Name of the module
            
        Returns:
            Full module configuration dictionary
        """
        if module_name not in self._modules:
            raise ValueError(f"Module '{module_name}' not registered")
        
        return self._modules[module_name].copy()
    
    def list_modules(self) -> list[str]:
        """List all registered modules"""
        return list(self._modules.keys())
    
    def list_module_datasources(self, module_name: str) -> list[str]:
        """
        List datasources available in a module
        
        Args:
            module_name: Name of the module
            
        Returns:
            List of datasource names
        """
        if module_name not in self._datasource_managers:
            return []
        
        return list(self._datasource_managers[module_name]._config.keys())
    
    def get_all_datasources(self) -> Dict[str, list[str]]:
        """
        Get a map of all modules and their datasources
        
        Returns:
            Dictionary mapping module names to lists of datasource names
        """
        return {
            module: self.list_module_datasources(module)
            for module in self._modules.keys()
        }


# Global singleton registry
module_registry = ModuleRegistry()


def auto_register_module(module_name: str, module_path: Path) -> None:
    """
    Convenience function to auto-register a module
    
    Call this from your module's __init__.py:
    
        from pathlib import Path
        from job_server_core.module_registry import auto_register_module
        
        auto_register_module("my_module", Path(__file__).parent.parent)
    
    Args:
        module_name: Name of the module (should match entry point)
        module_path: Path to the module directory (containing settings.toml)
    """
    settings_path = module_path / "settings.toml"
    module_registry.register_module(module_name, settings_path)
