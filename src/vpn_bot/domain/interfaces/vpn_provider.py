from dataclasses import dataclass
from typing import Protocol

from vpn_bot.domain.entities.vpn_server import VPNServer


@dataclass(frozen=True)
class CreatedPeer:
    """Результат создания peer на VPN-сервере."""

    public_key: str
    private_key: str
    preshared_key: str
    client_ip: str
    config_data: str
    vpn_link: str


class VPNProvider(Protocol):
    """Интерфейс VPN-провайдера."""

    async def create_peer(self, server: VPNServer) -> CreatedPeer:
        """Создать нового peer на сервере и вернуть конфигурацию."""
        ...

    async def remove_peer(self, server: VPNServer, public_key: str) -> None:
        """Удалить peer с сервера."""
        ...

    async def get_used_ips(self, server: VPNServer) -> set[str]:
        """Получить список занятых IP-адресов на сервере."""
        ...
