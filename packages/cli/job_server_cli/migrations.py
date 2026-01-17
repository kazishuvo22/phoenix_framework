"""Migration CLI commands"""
import typer
import os
from pathlib import Path
from job_server_core.migrations.manager import MigrationManager

def migrate_cmd(module: str, message: str = "auto migration", auto: bool = False):
    """Create migration"""
    module_path = f"modules/{module}" if not os.path.exists(module) else module
    if not os.path.exists(module_path):
        print(f"Module not found: {module}")
        return
    
    manager = MigrationManager()
    if not (Path(module_path) / "alembic.ini").exists():
        manager.init_migrations(module, module_path)
    
    manager.create_migration(module_path, message)
    if auto:
        manager.upgrade(module_path)

def migrate_up_cmd(module: str):
    """Upgrade database"""
    module_path = f"modules/{module}" if not os.path.exists(module) else module
    if not os.path.exists(module_path):
        print(f"Module not found: {module}")
        return
    MigrationManager().upgrade(module_path)

def migrate_down_cmd(module: str):
    """Downgrade database"""
    module_path = f"modules/{module}" if not os.path.exists(module) else module
    if not os.path.exists(module_path):
        print(f"Module not found: {module}")
        return
    MigrationManager().downgrade(module_path)
