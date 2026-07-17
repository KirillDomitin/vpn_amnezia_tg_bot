from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from vpn_bot.domain.entities.user import User
from vpn_bot.infrastructure.database.models.user import UserModel


class SQLAlchemyUserRepository:
    """SQLAlchemy реализация репозитория пользователей."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_telegram_id(self, telegram_id: int) -> User | None:
        stmt = select(UserModel).where(UserModel.telegram_id == telegram_id)
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_by_id(self, user_id: int) -> User | None:
        model = await self._session.get(UserModel, user_id)
        return self._to_entity(model) if model else None

    async def get_all_active(self) -> list[User]:
        stmt = select(UserModel).where(UserModel.is_active.is_(True))
        result = await self._session.execute(stmt)
        return [self._to_entity(model) for model in result.scalars().all()]

    async def create(self, telegram_id: int, username: str | None) -> User:
        model = UserModel(
            telegram_id=telegram_id,
            username=username,
            is_active=True,
        )
        self._session.add(model)
        await self._session.flush()
        return self._to_entity(model)

    async def deactivate(self, user_id: int) -> None:
        model = await self._session.get(UserModel, user_id)
        if model:
            model.is_active = False
            await self._session.flush()

    async def activate(self, user_id: int) -> None:
        model = await self._session.get(UserModel, user_id)
        if model:
            model.is_active = True
            await self._session.flush()

    @staticmethod
    def _to_entity(model: UserModel) -> User:
        return User(
            id=model.id,
            telegram_id=model.telegram_id,
            username=model.username,
            is_active=model.is_active,
            created_at=model.created_at,
        )
