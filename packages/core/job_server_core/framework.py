from .config import settings
from .datasources.manager import DataSourceManager
from .module_registry import module_registry

# Shared datasource manager for framework-level datasources
datasource_manager = DataSourceManager(settings.datasources)

# This file acts as a clean entry point for consumers to get framework objects.
#
# Usage:
#   - datasource_manager: Access shared/framework-level datasources
#   - module_registry: Access other modules' datasources and settings
