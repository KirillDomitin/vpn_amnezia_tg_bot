from sqlalchemy import BigInteger, Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from vpn_bot.infrastructure.database.models.base import Base


class UserModel(Base):
    """SQLAlchemy модель пользователя."""

    __tablename__ = "users"

    telegram_id: Mapped[int] = mapped_column(
        BigInteger,
        unique=True,
        nullable=False,
        index=True,
    )
    username: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    keys: Mapped[list["VPNKeyModel"]] = relationship(
        "VPNKeyModel",
        back_populates="user",
        lazy="selectin",
    )
