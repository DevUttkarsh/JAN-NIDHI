"""Initial JAN NIDHI normalized schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-05
"""
from collections.abc import Sequence

from alembic import op
from sqlalchemy import text

import app.models  # noqa: F401
from app.database.connection import Base

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql":
        for ext in ("vector", "postgis"):
            try:
                bind.execute(text(f"SAVEPOINT sp_{ext}"))
                bind.execute(text(f"CREATE EXTENSION IF NOT EXISTS {ext}"))
                bind.execute(text(f"RELEASE SAVEPOINT sp_{ext}"))
            except Exception:  # noqa: BLE001
                bind.execute(text(f"ROLLBACK TO SAVEPOINT sp_{ext}"))
    Base.metadata.create_all(bind=bind, checkfirst=True)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind, checkfirst=True)
