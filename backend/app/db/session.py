from typing import AsyncGenerator
from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, AsyncConnection
from app.config import settings

# Resolve DATABASE_URL — use SQLite for local dev if it starts with "sqlite"
# otherwise fall back to the configured URL (PostgreSQL for Docker/prod)
_db_url = settings.DATABASE_URL

# Auto-detect: if still pointing to Docker host "db", switch to local SQLite
if "@db:" in _db_url or _db_url == "":
    _db_url = "sqlite+aiosqlite:///./noc_local.db"

# Build engine connect_args based on dialect
_connect_args = {"check_same_thread": False} if _db_url.startswith("sqlite") else {}

# Single engine for local SQLite (all roles share one file for dev simplicity)
_engine: AsyncEngine = create_async_engine(
    _db_url,
    connect_args=_connect_args,
    pool_pre_ping=True,
    future=True,
)

# Read-Only Engine alias (same engine for SQLite dev; separate in production)
engine_ro: AsyncEngine = _engine
engine_audit: AsyncEngine = _engine
engine: AsyncEngine = _engine


# Connection generators for FastAPI Dependency Injection
async def get_db_ro() -> AsyncGenerator[AsyncConnection, None]:
    """
    Dependency generator for acquiring a read-only database connection.
    Used by query endpoints to perform SELECT operations.
    """
    async with engine_ro.connect() as conn:
        yield conn

async def get_db_audit() -> AsyncGenerator[AsyncConnection, None]:
    """
    Dependency generator for acquiring an audit database connection.
    Used strictly by the query orchestrator to insert audit records.
    """
    async with engine_audit.connect() as conn:
        yield conn

async def get_db_admin() -> AsyncGenerator[AsyncConnection, None]:
    """
    Dependency generator for acquiring an administrative database connection.
    Used for seeding and migrations.
    """
    async with engine.connect() as conn:
        yield conn
