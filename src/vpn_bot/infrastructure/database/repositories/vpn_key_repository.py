from datetime import datetime, timezone

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from vpn_bot.domain.entities.vpn_key import VPNKey
from vpn_bot.domain.enums import KeyStatus
from vpn_bot.infrastructure.database.models.vpn_key import VPNKeyModel


class SQLAlchemyVPNKeyRepository:
    """SQLAlchemy реализация репозитория VPN-ключей."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, key_id: int) -> VPNKey | None:
        model = await self._session.get(VPNKeyModel, key_id)
        return self._to_entity(model) if model else None

    async def get_by_user_id(
        self, user_id: int, status: KeyStatus | None = None,
    ) -> list[VPNKey]:
        stmt = select(VPNKeyModel).where(VPNKeyModel.user_id == user_id)
        if status is not None:
            stmt = stmt.where(VPNKeyModel.status == status)
        result = await self._session.execute(stmt)
        return [self._to_entity(model) for model in result.scalars().all()]

    async def count_active_by_user_id(self, user_id: int) -> int:
        stmt = (
            select(func.count())
            .select_from(VPNKeyModel)
            .where(
                VPNKeyModel.user_id == user_id,
                VPNKeyModel.status == KeyStatus.ACTIVE,
            )
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def create(
        self,
        user_id: int,
        server_id: int,
        public_key: str,
        private_key: str,
        preshared_key: str,
        client_ip: str,
        config_data: str,
        vpn_link: str,
    ) -> VPNKey:
        model = VPNKeyModel(
            user_id=user_id,
            server_id=server_id,
            public_key=public_key,
            private_key=private_key,
            preshared_key=preshared_key,
            client_ip=client_ip,
            config_data=config_data,
            vpn_link=vpn_link,
            status=KeyStatus.ACTIVE,
        )
        self._session.add(model)
        await self._session.flush()
        return self._to_entity(model)

    async def revoke(self, key_id: int) -> None:
        model = await self._session.get(VPNKeyModel, key_id)
        if model:
            model.status = KeyStatus.REVOKED
            model.revoked_at = datetime.now(tz=timezone.utc)
            await self._session.flush()

    async def revoke_all_by_user_id(self, user_id: int) -> None:
        now = datetime.now(tz=timezone.utc)
        stmt = (
            update(VPNKeyModel)
            .where(
                VPNKeyModel.user_id == user_id,
                VPNKeyModel.status == KeyStatus.ACTIVE,
            )
            .values(status=KeyStatus.REVOKED, revoked_at=now)
        )
        await self._session.execute(stmt)
        await self._session.flush()

    @staticmethod
    def _to_entity(model: VPNKeyModel) -> VPNKey:
        return VPNKey(
            id=model.id,
            user_id=model.user_id,
            server_id=model.server_id,
            public_key=model.public_key,
            private_key=model.private_key,
            preshared_key=model.preshared_key,
            client_ip=model.client_ip,
            config_data=model.config_data,
            vpn_link=model.vpn_link,
            status=KeyStatus(model.status),
            created_at=model.created_at,
            revoked_at=model.revoked_at,
        )
