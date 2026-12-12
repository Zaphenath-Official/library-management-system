import os

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession,
)

from .models import Base, Book,Member,Loan


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite+aiosqlite:///./library.db"
)

DEBUG = os.getenv("DEBUG", "false").lower() == "true"

engine = create_async_engine(
    DATABASE_URL,
    echo=DEBUG
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


async def create_tables():
    from features.core_library.fines.models import Fine
    from features.core_library.reservations.models import Reservation

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def check_database_connection():
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))