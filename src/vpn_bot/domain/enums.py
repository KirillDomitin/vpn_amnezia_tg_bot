from enum import StrEnum, auto


class KeyStatus(StrEnum):
    """Статус VPN-ключа."""

    ACTIVE = auto()
    REVOKED = auto()
