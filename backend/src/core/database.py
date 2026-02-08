"""
Database utilities for the AI Chatbot Integration feature.

Contains database connection, session management, and context managers.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

from src.config import settings


# Create async database engine
async_engine = create_async_engine(str(settings.database_url), echo=settings.debug)

# Create sync database engine for Alembic
sync_engine = create_engine(str(settings.database_url).replace('+asyncpg', ''), echo=settings.debug)

# Create async session maker
AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Create sync session maker for dependencies
SyncSessionLocal = sessionmaker(
    bind=sync_engine,
    expire_on_commit=False
)


def create_db_and_tables():
    """Create database tables based on SQLModel models."""
    SQLModel.metadata.create_all(sync_engine)


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Get an asynchronous database session.

    Yields:
        AsyncSession: Asynchronous database session
    """
    async with AsyncSessionLocal() as session:
        yield session


def get_db():
    """
    Get a synchronous database session dependency.

    Yields:
        SyncSessionLocal: Synchronous database session
    """
    db = SyncSessionLocal()
    try:
        yield db
    finally:
        db.close()


@asynccontextmanager
async def get_db_context() -> AsyncGenerator[AsyncSession, None]:
    """
    Get a database session context manager.

    Yields:
        AsyncSession: Asynchronous database session
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()