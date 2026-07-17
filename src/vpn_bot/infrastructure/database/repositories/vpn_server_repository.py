from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from vpn_bot.domain.entities.vpn_server import ObfuscationParams, VPNServer
from vpn_bot.infrastructure.database.models.vpn_server import VPNServerModel


class SQLAlchemyVPNServerRepository:
    """SQLAlchemy реализация репозитория VPN-серверов."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, server_id: int) -> VPNServer | None:
        model = await self._session.get(VPNServerModel, server_id)
        return self._to_entity(model) if model else None

    async def get_all_active(self) -> list[VPNServer]:
        stmt = select(VPNServerModel).where(VPNServerModel.is_active.is_(True))
        result = await self._session.execute(stmt)
        return [self._to_entity(model) for model in result.scalars().all()]

    @staticmethod
    def _to_entity(model: VPNServerModel) -> VPNServer:
        return VPNServer(
            id=model.id,
            name=model.name,
            host=model.host,
            port=model.port,
            public_key=model.public_key,
            subnet=model.subnet,
            interface_name=model.interface_name,
            container_name=model.container_name,
            ssh_port=model.ssh_port,
            ssh_user=model.ssh_user,
            ssh_key_path=model.ssh_key_path,
            obfuscation=ObfuscationParams(
                jc=model.jc,
                jmin=model.jmin,
                jmax=model.jmax,
                s1=model.s1,
                s2=model.s2,
                s3=model.s3,
                s4=model.s4,
                h1=model.h1,
                h2=model.h2,
                h3=model.h3,
                h4=model.h4,
                i1=model.i1,
                i2=model.i2,
                i3=model.i3,
                i4=model.i4,
                i5=model.i5,
            ),
            is_active=model.is_active,
        )
