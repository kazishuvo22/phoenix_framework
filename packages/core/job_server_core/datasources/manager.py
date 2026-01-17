import asyncio
from typing import Dict, Any
from job_server_core.config import DataSourceConfig
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from motor.motor_asyncio import AsyncIOMotorClient

class DataSourceManager:
    def __init__(self, config: Dict[str, DataSourceConfig]):
        self._config = config
        self._connections = {}
        self._lock = asyncio.Lock()

    async def get_session(self, name: str) -> Any:
        if name not in self._config:
            raise ValueError(f"Data source '{name}' not configured.")
        provider = self._config[name].provider
        if provider in ["pgsql", "mysql"]:
            return await self._get_sql_session(name)
        elif provider == "mongodb":
            return await self._get_mongodb_db(name)
        else:
            raise NotImplementedError(f"Provider '{provider}' is not supported.")

    async def _get_sql_session(self, name: str) -> AsyncSession:
        async with self._lock:
            if name not in self._connections:
                engine = create_async_engine(self._config[name].url)
                self._connections[name] = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        SessionLocal = self._connections[name]
        return SessionLocal()

    async def _get_mongodb_db(self, name: str):
        async with self._lock:
            if name not in self._connections:
                client = AsyncIOMotorClient(self._config[name].url)
                self._connections[name] = client
        db_name = self._config[name].database
        if not db_name:
            raise ValueError(f"MongoDB source '{name}' is missing 'database' name.")
        return self._connections[name][db_name]
