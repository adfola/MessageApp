import logging
from typing import AsyncIterator

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings
from app.db.base import Base

DATABASE_URL = settings.database_url

engine = create_async_engine(
    DATABASE_URL,
    echo=settings.debug,
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
)


async def get_db() -> AsyncIterator[AsyncSession]:
    async with AsyncSessionLocal() as session:
        yield session


async def init_db() -> None:
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            # User profile columns
            await conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS public_key VARCHAR(1000);"))
            await conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS phone_number VARCHAR(20);"))
            await conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS status_text VARCHAR(100) DEFAULT 'Hey there! I am using SecureChat.';"))
            # Chat archive columns
            await conn.execute(text("ALTER TABLE chats ADD COLUMN IF NOT EXISTS is_archived_by_1 BOOLEAN DEFAULT FALSE;"))
            await conn.execute(text("ALTER TABLE chats ADD COLUMN IF NOT EXISTS is_archived_by_2 BOOLEAN DEFAULT FALSE;"))
    except SQLAlchemyError as exc:
        logging.warning("Database initialization skipped: %s", exc)


async def check_database_connection() -> bool:
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False