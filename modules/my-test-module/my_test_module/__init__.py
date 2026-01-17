from pathlib import Path
from job_server_core.module_registry import auto_register_module

__version__ = "0.1.0"

# Auto-register this module with the framework
auto_register_module("my_test_module", Path(__file__).parent.parent)
