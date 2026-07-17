from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from vpn_bot.infrastructure.database.models.base import Base


class VPNServerModel(Base):
    """SQLAlchemy модель VPN-сервера."""

    __tablename__ = "vpn_servers"

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    host: Mapped[str] = mapped_column(String(255), nullable=False)
    port: Mapped[int] = mapped_column(Integer, nullable=False)
    public_key: Mapped[str] = mapped_column(String(255), nullable=False)
    subnet: Mapped[str] = mapped_column(String(45), nullable=False)
    interface_name: Mapped[str] = mapped_column(String(50), nullable=False)
    container_name: Mapped[str] = mapped_column(String(100), nullable=False)
    ssh_port: Mapped[int] = mapped_column(Integer, default=22, nullable=False)
    ssh_user: Mapped[str] = mapped_column(String(100), nullable=False)
    ssh_key_path: Mapped[str] = mapped_column(String(500), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Параметры обфускации AmneziaWG
    jc: Mapped[int] = mapped_column(Integer, nullable=False)
    jmin: Mapped[int] = mapped_column(Integer, nullable=False)
    jmax: Mapped[int] = mapped_column(Integer, nullable=False)
    s1: Mapped[int] = mapped_column(Integer, nullable=False)
    s2: Mapped[int] = mapped_column(Integer, nullable=False)
    s3: Mapped[int] = mapped_column(Integer, nullable=False)
    s4: Mapped[int] = mapped_column(Integer, nullable=False)
    h1: Mapped[str] = mapped_column(String(100), nullable=False)
    h2: Mapped[str] = mapped_column(String(100), nullable=False)
    h3: Mapped[str] = mapped_column(String(100), nullable=False)
    h4: Mapped[str] = mapped_column(String(100), nullable=False)
    i1: Mapped[str] = mapped_column(Text, default="", nullable=False)
    i2: Mapped[str] = mapped_column(Text, default="", nullable=False)
    i3: Mapped[str] = mapped_column(Text, default="", nullable=False)
    i4: Mapped[str] = mapped_column(Text, default="", nullable=False)
    i5: Mapped[str] = mapped_column(Text, default="", nullable=False)

    keys: Mapped[list["VPNKeyModel"]] = relationship(
        "VPNKeyModel",
        back_populates="server",
        lazy="selectin",
    )
