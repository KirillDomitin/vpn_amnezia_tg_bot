from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class User:
    """Пользователь системы."""

    id: int
    telegram_id: int
    username: str | None
    is_active: bool
    created_at: datetime = field(default_factory=datetime.utcnow)
