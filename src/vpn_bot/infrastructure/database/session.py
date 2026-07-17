from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def create_session_factory(database_url: str) -> async_sessionmaker[AsyncSession]:
    """Создать фабрику асинхронных сессий.

    Args:
        database_url: строка подключения к БД
            (например, 'sqlite+aiosqlite:///./data/vpn_bot.db').

    Returns:
        Фабрика сессий SQLAlchemy.
    """
    engine = create_async_engine(
        database_url,
        echo=False,
    )
    return async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )


async def get_session(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncGenerator[AsyncSession, None]:
    """Получить сессию БД с автоматическим закрытием.

    Args:
        session_factory: фабрика сессий SQLAlchemy.

    Yields:
        Асинхронная сессия SQLAlchemy.
    """
    async with session_factory() as session:
        yield session
