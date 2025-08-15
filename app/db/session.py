from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

web_engine = create_async_engine(
    settings.ASYNC_DATABASE_URI,
    pool_pre_ping=True,
    echo=False,
)
AsyncSessionLocal = sessionmaker(
    web_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


@asynccontextmanager
async def get_worker_db_session():
    worker_engine = create_async_engine(settings.ASYNC_DATABASE_URI)
    WorkerSessionLocal = sessionmaker(
        worker_engine, class_=AsyncSession, expire_on_commit=False
    )
    session = WorkerSessionLocal()
    try:
        yield session
    finally:
        await session.close()

        await worker_engine.dispose()
