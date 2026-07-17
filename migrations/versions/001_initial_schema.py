"""Initial schema — users, vpn_keys, vpn_servers.

Revision ID: 001
Revises: None
Create Date: 2026-07-17

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("telegram_id", sa.BigInteger, unique=True, nullable=False, index=True),
        sa.Column("username", sa.String(255), nullable=True),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("1")),
        sa.Column(
            "created_at",
            sa.DateTime,
            nullable=False,
            server_default=sa.func.now(),
        ),
    )

    op.create_table(
        "vpn_servers",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(100), unique=True, nullable=False),
        sa.Column("host", sa.String(255), nullable=False),
        sa.Column("port", sa.Integer, nullable=False),
        sa.Column("public_key", sa.String(255), nullable=False),
        sa.Column("subnet", sa.String(45), nullable=False),
        sa.Column("interface_name", sa.String(50), nullable=False),
        sa.Column("container_name", sa.String(100), nullable=False),
        sa.Column("ssh_port", sa.Integer, nullable=False, server_default=sa.text("22")),
        sa.Column("ssh_user", sa.String(100), nullable=False),
        sa.Column("ssh_key_path", sa.String(500), nullable=False),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("1")),
        # Обфускация AmneziaWG
        sa.Column("jc", sa.Integer, nullable=False),
        sa.Column("jmin", sa.Integer, nullable=False),
        sa.Column("jmax", sa.Integer, nullable=False),
        sa.Column("s1", sa.Integer, nullable=False),
        sa.Column("s2", sa.Integer, nullable=False),
        sa.Column("s3", sa.Integer, nullable=False),
        sa.Column("s4", sa.Integer, nullable=False),
        sa.Column("h1", sa.String(100), nullable=False),
        sa.Column("h2", sa.String(100), nullable=False),
        sa.Column("h3", sa.String(100), nullable=False),
        sa.Column("h4", sa.String(100), nullable=False),
        sa.Column("i1", sa.Text, nullable=False, server_default=sa.text("''")),
        sa.Column("i2", sa.Text, nullable=False, server_default=sa.text("''")),
        sa.Column("i3", sa.Text, nullable=False, server_default=sa.text("''")),
        sa.Column("i4", sa.Text, nullable=False, server_default=sa.text("''")),
        sa.Column("i5", sa.Text, nullable=False, server_default=sa.text("''")),
        sa.Column(
            "created_at",
            sa.DateTime,
            nullable=False,
            server_default=sa.func.now(),
        ),
    )

    op.create_table(
        "vpn_keys",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column(
            "user_id",
            sa.Integer,
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column(
            "server_id",
            sa.Integer,
            sa.ForeignKey("vpn_servers.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column("public_key", sa.String(255), unique=True, nullable=False),
        sa.Column("private_key", sa.String(255), nullable=False),
        sa.Column("preshared_key", sa.String(255), nullable=False),
        sa.Column("client_ip", sa.String(45), nullable=False),
        sa.Column("config_data", sa.Text, nullable=False),
        sa.Column("vpn_link", sa.Text, nullable=False),
        sa.Column(
            "status",
            sa.String(20),
            nullable=False,
            server_default=sa.text("'active'"),
            index=True,
        ),
        sa.Column("revoked_at", sa.DateTime, nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime,
            nullable=False,
            server_default=sa.func.now(),
        ),
    )


def downgrade() -> None:
    op.drop_table("vpn_keys")
    op.drop_table("vpn_servers")
    op.drop_table("users")
