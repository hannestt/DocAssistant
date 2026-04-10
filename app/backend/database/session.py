import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from .models import Base

_engine = None
_SessionLocal = None


def _get_engine():
    global _engine, _SessionLocal
    if _engine is None:
        url = os.getenv("POSTGRES_URL")
        if not url:
            raise RuntimeError("POSTGRES_URL environment variable is not set")
        _engine = create_async_engine(url, echo=False)
        _SessionLocal = async_sessionmaker(
            bind=_engine,
            class_=AsyncSession,
            expire_on_commit=False,
        )
    return _engine, _SessionLocal


async def init_db() -> None:
    """Create all tables if they don't exist. Called once at app startup."""
    engine, _ = _get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    """FastAPI dependency that yields an AsyncSession per request."""
    _, SessionLocal = _get_engine()
    async with SessionLocal() as session:
        yield session
