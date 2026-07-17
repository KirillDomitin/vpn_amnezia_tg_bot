from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from vpn_bot.domain.enums import KeyStatus
from vpn_bot.infrastructure.database.models.base import Base


class VPNKeyModel(Base):
    """SQLAlchemy модель VPN-ключа."""

    __tablename__ = "vpn_keys"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    server_id: Mapped[int] = mapped_column(
        ForeignKey("vpn_servers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    public_key: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    private_key: Mapped[str] = mapped_column(String(255), nullable=False)
    preshared_key: Mapped[str] = mapped_column(String(255), nullable=False)
    client_ip: Mapped[str] = mapped_column(String(45), nullable=False)
    config_data: Mapped[str] = mapped_column(Text, nullable=False)
    vpn_link: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        default=KeyStatus.ACTIVE,
        nullable=False,
        index=True,
    )
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
        default=None,
    )

    user: Mapped["UserModel"] = relationship(
        "UserModel",
        back_populates="keys",
    )
    server: Mapped["VPNServerModel"] = relationship(
        "VPNServerModel",
        back_populates="keys",
    )
