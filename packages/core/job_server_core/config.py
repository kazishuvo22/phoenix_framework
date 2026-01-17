import os
from typing import Dict, Any
from pathlib import Path
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict
import tomli


class ApiSettings(BaseModel):
    host: str = "127.0.0.1"
    port: int = 8000


class CelerySettings(BaseModel):
    broker_url: str = "redis://localhost:6379/0"
    result_backend: str = "redis://localhost:6379/0"


class DataSourceConfig(BaseModel):
    provider: str
    url: str
    database: str | None = None


class FrameworkSettings(BaseSettings):
    """The single source of truth for all configuration."""
    model_config = SettingsConfigDict(
        toml_file=os.getenv("JOB_SERVER_CONFIG", "settings.toml"),
        # REMOVE: toml_section_prefix="job_server",  ← Delete this line
        case_sensitive=False
    )
    api: ApiSettings = ApiSettings()
    celery: CelerySettings = CelerySettings()
    datasources: Dict[str, DataSourceConfig] = {}
    custom: Dict[str, Any] = {}

    def __init__(self, **kwargs):
        # Load from TOML file if it exists
        toml_file = Path(os.getenv("JOB_SERVER_CONFIG", "settings.toml"))
        toml_data = {}

        if toml_file.exists():
            with open(toml_file, "rb") as f:
                toml_content = tomli.load(f)
                # Extract job_server section
                toml_data = toml_content.get("job_server", {})

        # Merge TOML data with kwargs
        merged_data = {**toml_data, **kwargs}
        super().__init__(**merged_data)


# This global, singleton instance is imported by all other parts of the framework.
settings = FrameworkSettings()