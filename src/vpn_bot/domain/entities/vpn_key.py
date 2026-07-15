from dataclasses import dataclass, field
from datetime import datetime

from vpn_bot.domain.enums import KeyStatus


@dataclass
class VPNKey:
    """VPN-ключ пользователя."""

    id: int
    user_id: int
    server_id: int
    public_key: str
    private_key: str
    preshared_key: str
    client_ip: str
    config_data: str
    vpn_link: str
    status: KeyStatus
    created_at: datetime = field(default_factory=datetime.utcnow)
    revoked_at: datetime | None = None
