import os
from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

#Связь базы данных с сервисом
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:pass@localhost:5432/app")

engine = create_async_engine(DATABASE_URL, pool_size=10, max_overflow=20)
Session = async_sessionmaker(engine, expire_on_commit=False)

async def get_session() -> AsyncIterator[AsyncSession]:
    async with Session() as session:
        yield session