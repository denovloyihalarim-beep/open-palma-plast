from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from .config import DATABASE_URL

engine = create_async_engine(DATABASE_URL, pool_pre_ping=True)
Session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    pass


async def get_session():
    async with Session() as session:
        yield session


async def init_db():
    from . import models  # noqa: F401  (jadvallarni ro'yxatga olish)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
