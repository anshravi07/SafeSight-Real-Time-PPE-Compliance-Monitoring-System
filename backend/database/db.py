"""
Database setup using SQLAlchemy async with SQLite.
"""
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from backend.config import DATABASE_URL, DB_DIR

# Ensure database directory exists
DB_DIR.mkdir(parents=True, exist_ok=True)

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def init_db():
    """Create all database tables."""
    async with engine.begin() as conn:
        from backend.database.models import Violation, DetectionStat
        await conn.run_sync(Base.metadata.create_all)
    print("[SafeSight] Database initialized.")


async def get_session() -> AsyncSession:
    """Get a database session."""
    async with async_session() as session:
        yield session
