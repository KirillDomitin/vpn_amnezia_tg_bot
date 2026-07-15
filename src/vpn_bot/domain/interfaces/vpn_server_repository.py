from typing import Protocol

from vpn_bot.domain.entities.vpn_server import VPNServer


class VPNServerRepository(Protocol):
    """Интерфейс репозитория VPN-серверов."""

    async def get_by_id(self, server_id: int) -> VPNServer | None: ...

    async def get_all_active(self) -> list[VPNServer]: ...
