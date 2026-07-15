from typing import Protocol

from vpn_bot.domain.entities.vpn_key import VPNKey
from vpn_bot.domain.enums import KeyStatus


class VPNKeyRepository(Protocol):
    """Интерфейс репозитория VPN-ключей."""

    async def get_by_id(self, key_id: int) -> VPNKey | None: ...

    async def get_by_user_id(
        self, user_id: int, status: KeyStatus | None = None,
    ) -> list[VPNKey]: ...

    async def count_active_by_user_id(self, user_id: int) -> int: ...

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
    ) -> VPNKey: ...

    async def revoke(self, key_id: int) -> None: ...

    async def revoke_all_by_user_id(self, user_id: int) -> None: ...
