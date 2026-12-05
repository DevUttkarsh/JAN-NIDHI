import uuid
from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base
from app.models.mixins import (
    SoftDeleteMixin,
    SourceTraceabilityMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)


class GovernmentLevel(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Central, State/UT, District, Municipal, or Panchayati Raj level."""

    __tablename__ = "government_levels"

    code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class GovernmentSource(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Authorized public data source or official government API."""

    __tablename__ = "government_sources"
    __table_args__ = (Index("ix_gov_sources_status_type", "integration_status", "source_type"),)

    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    source_type: Mapped[str] = mapped_column(String(64), nullable=False)  # central_api | state_ifms | local_portal | open_data
    government_level_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("government_levels.id", ondelete="SET NULL"), nullable=True
    )
    state_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("states.id", ondelete="SET NULL"), nullable=True, index=True
    )
    base_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    dataset_categories: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    integration_status: Mapped[str] = mapped_column(
        String(50), default="not_integrated", nullable=False, index=True
    )  # active | connected | pending_authorization | not_integrated | temporarily_unavailable | failed_synchronization
    update_frequency: Mapped[str | None] = mapped_column(String(120), nullable=True)
    coverage_limitations: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    connectors: Mapped[list["ApiConnector"]] = relationship(back_populates="source", cascade="all, delete-orphan")


class ApiConnector(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Connector configuration binding a GovernmentSource to a Python connector class."""

    __tablename__ = "api_connectors"

    source_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("government_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    connector_key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(200), nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    schedule_cron: Mapped[str | None] = mapped_column(String(64), nullable=True)
    config_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    last_run_status: Mapped[str] = mapped_column(String(50), default="never_run", nullable=False)
    last_run_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    source: Mapped["GovernmentSource"] = relationship(back_populates="connectors")


class Department(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, SourceTraceabilityMixin, Base):
    __tablename__ = "departments"
    __table_args__ = (UniqueConstraint("source_id", "external_record_id", name="uq_department_source_ext"),)

    name: Mapped[str] = mapped_column(String(220), nullable=False, index=True)
    code: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    government_level_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("government_levels.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    state_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("states.id", ondelete="SET NULL"), nullable=True, index=True
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class Scheme(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, SourceTraceabilityMixin, Base):
    __tablename__ = "schemes"
    __table_args__ = (UniqueConstraint("source_id", "external_record_id", name="uq_scheme_source_ext"),)

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    scheme_code: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    department_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("departments.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    government_level_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("government_levels.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    state_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("states.id", ondelete="SET NULL"), nullable=True, index=True
    )
    geographical_coverage: Mapped[str] = mapped_column(String(200), default="All India", nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    financial_year_label: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
