"""Add phone_number and multi-channel OTP support to users and otp_codes.

Revision ID: 0002_phone_otp_support
Revises: 0001_initial_schema
Create Date: 2026-12-08
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_phone_otp_support"
down_revision: str | None = "0001_initial_schema"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _has_column(inspector: sa.Inspector, table: str, column: str) -> bool:
    return any(col["name"] == column for col in inspector.get_columns(table))


def _has_index(inspector: sa.Inspector, table: str, index_name: str) -> bool:
    return any(idx["name"] == index_name for idx in inspector.get_indexes(table))


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if inspector.has_table("users"):
        with op.batch_alter_table("users") as batch_op:
            batch_op.alter_column("email", existing_type=sa.String(length=255), nullable=True)
            if not _has_column(inspector, "users", "phone_number"):
                batch_op.add_column(sa.Column("phone_number", sa.String(length=32), nullable=True))
        inspector = sa.inspect(bind)
        if not _has_index(inspector, "users", "ix_users_phone_number"):
            op.create_index("ix_users_phone_number", "users", ["phone_number"], unique=True)

    if inspector.has_table("otp_codes"):
        with op.batch_alter_table("otp_codes") as batch_op:
            batch_op.alter_column("email", existing_type=sa.String(length=255), nullable=True)
            if not _has_column(inspector, "otp_codes", "phone_number"):
                batch_op.add_column(sa.Column("phone_number", sa.String(length=32), nullable=True))
            if not _has_column(inspector, "otp_codes", "channel"):
                batch_op.add_column(
                    sa.Column(
                        "channel",
                        sa.String(length=16),
                        nullable=False,
                        server_default="email",
                    )
                )
            if not _has_column(inspector, "otp_codes", "target"):
                batch_op.add_column(
                    sa.Column(
                        "target",
                        sa.String(length=255),
                        nullable=False,
                        server_default="",
                    )
                )

        bind.execute(
            sa.text(
                "UPDATE otp_codes SET target = LOWER(COALESCE(email, '')) "
                "WHERE target = '' AND email IS NOT NULL"
            )
        )
        inspector = sa.inspect(bind)
        if not _has_index(inspector, "otp_codes", "ix_otp_codes_phone_number"):
            op.create_index("ix_otp_codes_phone_number", "otp_codes", ["phone_number"], unique=False)
        if not _has_index(inspector, "otp_codes", "ix_otp_codes_target"):
            op.create_index("ix_otp_codes_target", "otp_codes", ["target"], unique=False)


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    if inspector.has_table("otp_codes"):
        if _has_index(inspector, "otp_codes", "ix_otp_codes_target"):
            op.drop_index("ix_otp_codes_target", table_name="otp_codes")
        if _has_index(inspector, "otp_codes", "ix_otp_codes_phone_number"):
            op.drop_index("ix_otp_codes_phone_number", table_name="otp_codes")
        with op.batch_alter_table("otp_codes") as batch_op:
            if _has_column(inspector, "otp_codes", "target"):
                batch_op.drop_column("target")
            if _has_column(inspector, "otp_codes", "channel"):
                batch_op.drop_column("channel")
            if _has_column(inspector, "otp_codes", "phone_number"):
                batch_op.drop_column("phone_number")

    if inspector.has_table("users"):
        if _has_index(inspector, "users", "ix_users_phone_number"):
            op.drop_index("ix_users_phone_number", table_name="users")
        with op.batch_alter_table("users") as batch_op:
            if _has_column(inspector, "users", "phone_number"):
                batch_op.drop_column("phone_number")
