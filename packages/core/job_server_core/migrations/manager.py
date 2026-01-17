"""Database migration manager for Phoenix Framework"""
import os
from pathlib import Path
from typing import Optional
import importlib.metadata
from alembic import command
from alembic.config import Config
from job_server_core.config import settings

class MigrationManager:
    def __init__(self):
        pass

    def init_migrations(self, module_name: str, module_path: str):
        """Initialize Alembic for a module"""
        migrations_dir = Path(module_path) / "migrations"

        if migrations_dir.exists():
            print(f"Migrations already initialized for {module_name}")
            return

        print(f"Initializing migrations for {module_name}...")

        alembic_ini = Path(module_path) / "alembic.ini"
        with open(alembic_ini, "w") as f:
            f.write("[alembic]\n")
            f.write("script_location = migrations\n")
            f.write("prepend_sys_path = .\n\n")

            f.write("[loggers]\n")
            f.write("keys = root,sqlalchemy,alembic\n\n")

            f.write("[handlers]\n")
            f.write("keys = console\n\n")

            f.write("[formatters]\n")
            f.write("keys = generic\n\n")

            # FIXED: Added qualname to all logger sections
            f.write("[logger_root]\n")
            f.write("level = WARN\n")
            f.write("handlers = console\n")
            f.write("qualname =\n\n")

            f.write("[logger_sqlalchemy]\n")
            f.write("level = WARN\n")
            f.write("handlers =\n")
            f.write("qualname = sqlalchemy.engine\n\n")

            f.write("[logger_alembic]\n")
            f.write("level = INFO\n")
            f.write("handlers =\n")
            f.write("qualname = alembic\n\n")

            f.write("[handler_console]\n")
            f.write("class = StreamHandler\n")
            f.write("args = (sys.stderr,)\n")
            f.write("level = NOTSET\n")
            f.write("formatter = generic\n\n")

            f.write("[formatter_generic]\n")
            f.write("format = %(levelname)-5.5s [%(name)s] %(message)s\n")

        migrations_dir.mkdir()
        (migrations_dir / "versions").mkdir()

        # Generate env.py with proper module settings support
        with open(migrations_dir / "env.py", "w") as f:
            f.write('"""Alembic migration environment"""\n')
            f.write('import asyncio\n')
            f.write('import os\n')
            f.write('from pathlib import Path\n')
            f.write('from logging.config import fileConfig\n')
            f.write('from sqlalchemy import pool\n')
            f.write('from sqlalchemy.engine import Connection\n')
            f.write('from sqlalchemy.ext.asyncio import async_engine_from_config\n')
            f.write('from alembic import context\n')
            f.write('from pydantic import BaseModel\n')
            f.write('from pydantic_settings import BaseSettings, SettingsConfigDict, TomlConfigSettingsSource\n')
            f.write('from pydantic_settings.sources import PydanticBaseSettingsSource\n\n')
            f.write('from typing import Dict, Any\n\n')

            # Define DataSourceConfig directly (can't import in migration context)
            f.write(
                '# Define config models directly (cant import from core in migration context)\n')
            f.write('class DataSourceConfig(BaseModel):\n')
            f.write('    provider: str\n')
            f.write('    url: str\n')
            f.write('    database: str | None = None\n\n')

            # Load module-specific settings
            f.write('# Load module-specific settings\n')
            f.write('module_dir = Path(__file__).parent.parent\n')
            f.write('settings_file = module_dir / "settings.toml"\n\n')

            f.write('class ModuleSettings(BaseSettings):\n')
            f.write('    model_config = SettingsConfigDict(\n')
            f.write('        toml_file=str(settings_file),\n')
            f.write('        case_sensitive=False\n')
            f.write('    )\n')
            f.write('    datasources: Dict[str, DataSourceConfig] = {}\n')
            f.write('    custom: Dict[str, Any] = {}\n\n')
            f.write('    @classmethod\n')
            f.write(
                '    def settings_customise_sources(cls, settings_cls, init_settings, env_settings, dotenv_settings, file_secret_settings):\n')
            f.write('        from pydantic_settings import TomlConfigSettingsSource\n')
            f.write(
                '        return (init_settings, TomlConfigSettingsSource(settings_cls), env_settings)\n\n')

            f.write('# Only load if settings.toml exists\n')
            f.write('if settings_file.exists():\n')
            f.write('    module_settings = ModuleSettings()\n')
            f.write('else:\n')
            f.write('    module_settings = None\n\n')

            f.write('config = context.config\n\n')
            f.write('if config.config_file_name is not None:\n')
            f.write('    fileConfig(config.config_file_name)\n\n')

            f.write('try:\n')
            f.write(f'    from {module_name.replace("-", "_")}.models import Base\n')
            f.write('    target_metadata = Base.metadata\n')
            f.write('except ImportError as e:\n')
            f.write('    print(f"Warning: Could not import models: {e}")\n')
            f.write('    target_metadata = None\n\n')

            f.write('def get_url():\n')
            f.write('    """Get database URL from module settings"""\n')
            f.write('    if module_settings and module_settings.datasources:\n')
            f.write('        ds_name = list(module_settings.datasources.keys())[0]\n')
            f.write('        return module_settings.datasources[ds_name].url\n')
            f.write('    raise ValueError("No datasources configured. Please configure datasources in settings.toml")\n\n')

            f.write('def run_migrations_offline():\n')
            f.write('    url = get_url()\n')
            f.write(
                '    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)\n')
            f.write('    with context.begin_transaction():\n')
            f.write('        context.run_migrations()\n\n')

            f.write('def do_run_migrations(connection):\n')
            f.write(
                '    context.configure(connection=connection, target_metadata=target_metadata)\n')
            f.write('    with context.begin_transaction():\n')
            f.write('        context.run_migrations()\n\n')

            f.write('async def run_async_migrations():\n')
            f.write('    configuration = config.get_section(config.config_ini_section)\n')
            f.write('    configuration["sqlalchemy.url"] = get_url()\n')
            f.write(
                '    connectable = async_engine_from_config(configuration, prefix="sqlalchemy.", poolclass=pool.NullPool)\n')
            f.write('    async with connectable.connect() as connection:\n')
            f.write('        await connection.run_sync(do_run_migrations)\n')
            f.write('    await connectable.dispose()\n\n')

            f.write('def run_migrations_online():\n')
            f.write('    asyncio.run(run_async_migrations())\n\n')

            f.write('if context.is_offline_mode():\n')
            f.write('    run_migrations_offline()\n')
            f.write('else:\n')
            f.write('    run_migrations_online()\n')

        with open(migrations_dir / "script.py.mako", "w") as f:
            f.write('"""${message}\n\n')
            f.write('Revision ID: ${up_revision}\n')
            f.write('Revises: ${down_revision | comma,n}\n')
            f.write('Create Date: ${create_date}\n\n')
            f.write('"""\n')
            f.write('from alembic import op\n')
            f.write('import sqlalchemy as sa\n')
            f.write('${imports if imports else ""}\n\n')
            f.write('revision = ${repr(up_revision)}\n')
            f.write('down_revision = ${repr(down_revision)}\n')
            f.write('branch_labels = ${repr(branch_labels)}\n')
            f.write('depends_on = ${repr(depends_on)}\n\n')
            f.write('def upgrade():\n')
            f.write('    ${upgrades if upgrades else "pass"}\n\n')
            f.write('def downgrade():\n')
            f.write('    ${downgrades if downgrades else "pass"}\n')

        print(f"Migrations initialized: {migrations_dir}")

    def create_migration(self, module_path: str, message: str = "auto migration"):
        """Create migration - must run from module directory"""
        alembic_ini = Path(module_path) / "alembic.ini"
        if not alembic_ini.exists():
            print("Migrations not initialized")
            return

        # Save current directory
        original_dir = os.getcwd()

        try:
            # Change to module directory
            os.chdir(module_path)

            # Create config with correct path
            alembic_cfg = Config("alembic.ini")

            # Run migration
            command.revision(alembic_cfg, message=message, autogenerate=True)
            print(f"Migration created: {message}")

        finally:
            # Always return to original directory
            os.chdir(original_dir)

    def upgrade(self, module_path: str):
        """Upgrade database"""
        alembic_ini = Path(module_path) / "alembic.ini"
        if not alembic_ini.exists():
            print("Migrations not initialized")
            return

        original_dir = os.getcwd()

        try:
            os.chdir(module_path)
            alembic_cfg = Config("alembic.ini")
            command.upgrade(alembic_cfg, "head")
            print("Database upgraded to latest version")

        finally:
            os.chdir(original_dir)

    def downgrade(self, module_path: str):
        """Downgrade database"""
        alembic_ini = Path(module_path) / "alembic.ini"
        if not alembic_ini.exists():
            print("Migrations not initialized")
            return

        original_dir = os.getcwd()

        try:
            os.chdir(module_path)
            alembic_cfg = Config("alembic.ini")
            command.downgrade(alembic_cfg, "-1")
            print("Database downgraded by one revision")

        finally:
            os.chdir(original_dir)
