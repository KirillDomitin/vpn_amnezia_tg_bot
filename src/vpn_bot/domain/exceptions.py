class DomainError(Exception):
    """Базовое исключение доменного слоя."""


class UserNotWhitelistedError(DomainError):
    """Пользователь не найден в whitelist."""

    def __init__(self, telegram_id: int) -> None:
        self.telegram_id = telegram_id
        super().__init__(f"User {telegram_id} is not whitelisted")


class UserAlreadyExistsError(DomainError):
    """Пользователь уже существует в whitelist."""

    def __init__(self, telegram_id: int) -> None:
        self.telegram_id = telegram_id
        super().__init__(f"User {telegram_id} already exists")


class KeyLimitReachedError(DomainError):
    """Достигнут лимит ключей для пользователя."""

    def __init__(self, user_id: int, limit: int) -> None:
        self.user_id = user_id
        self.limit = limit
        super().__init__(f"User {user_id} has reached the key limit of {limit}")


class ServerUnavailableError(DomainError):
    """VPN-сервер недоступен."""

    def __init__(self, server_id: int) -> None:
        self.server_id = server_id
        super().__init__(f"VPN server {server_id} is unavailable")


class KeyAlreadyRevokedError(DomainError):
    """Ключ уже отозван."""

    def __init__(self, key_id: int) -> None:
        self.key_id = key_id
        super().__init__(f"VPN key {key_id} is already revoked")


class KeyNotFoundError(DomainError):
    """Ключ не найден."""

    def __init__(self, key_id: int) -> None:
        self.key_id = key_id
        super().__init__(f"VPN key {key_id} not found")


class VPNProviderError(DomainError):
    """Ошибка при взаимодействии с VPN-провайдером."""
