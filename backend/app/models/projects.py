import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Float, ForeignKey, Index, Numeric, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base
from app.models.mixins import (
    SoftDeleteMixin,
    SourceTraceabilityMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)


class Contractor(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, SourceTraceabilityMixin, Base):
    """Publicly listed contractor or executing agency (strictly non-accusatory)."""

    __tablename__ = "contractors"
    __table_args__ = (UniqueConstraint("source_id", "external_record_id", name="uq_contractor_source_ext"),)

    name: Mapped[str] = mapped_column(String(220), nullable=False, index=True)
    registration_number: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    registration_authority: Mapped[str | None] = mapped_column(String(180), nullable=True)
    entity_type: Mapped[str | None] = mapped_column(String(80), nullable=True)
    state_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("states.id", ondelete="SET NULL"), nullable=True, index=True
    )


class Project(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, SourceTraceabilityMixin, Base):
    __tablename__ = "projects"
    __table_args__ = (
        UniqueConstraint("source_id", "external_record_id", name="uq_project_source_ext"),
        Index("ix_projects_state_status", "state_id", "status"),
    )

    project_code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(280), nullable=False, index=True)
    category: Mapped[str] = mapped_column(
        String(64), default="infrastructure", nullable=False, index=True
    )  # road | building | water_supply | drainage | health | education | infrastructure
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    government_level_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("government_levels.id", ondelete="RESTRICT"), nullable=False
    )
    department_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("departments.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    scheme_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True, index=True
    )
    state_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("states.id", ondelete="SET NULL"), nullable=True, index=True
    )
    district_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("districts.id", ondelete="SET NULL"), nullable=True, index=True
    )
    block_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("blocks.id", ondelete="SET NULL"), nullable=True
    )
    local_body_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("local_bodies.id", ondelete="SET NULL"), nullable=True
    )
    location_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("geographical_locations.id", ondelete="SET NULL"), nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(50), default="in_progress", nullable=False, index=True
    )  # planned | sanctioned | in_progress | completed | stalled | delayed
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expected_completion_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    actual_completion_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Officially reported physical progress kept strictly separate from financial utilization
    official_physical_progress_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    physical_progress_reported_at: Mapped[date | None] = mapped_column(Date, nullable=True)


class ProjectContract(UUIDPrimaryKeyMixin, TimestampMixin, SourceTraceabilityMixin, Base):
    __tablename__ = "project_contracts"

    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    contractor_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("contractors.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    department_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True
    )
    contract_reference: Mapped[str | None] = mapped_column(String(120), nullable=True)
    contract_amount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    award_date: Mapped[date | None] = mapped_column(Date, nullable=True)


class ProjectMilestone(UUIDPrimaryKeyMixin, TimestampMixin, SourceTraceabilityMixin, Base):
    __tablename__ = "project_milestones"

    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(220), nullable=False)
    target_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    completed_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="pending", nullable=False)
    weight_pct: Mapped[float | None] = mapped_column(Float, nullable=True)


class ProjectProgress(UUIDPrimaryKeyMixin, TimestampMixin, SourceTraceabilityMixin, Base):
    """Historical log of officially reported physical progress."""

    __tablename__ = "project_progress"

    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    reported_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    physical_progress_pct: Mapped[float] = mapped_column(Float, nullable=False)
    stage_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    reporting_agency: Mapped[str | None] = mapped_column(String(200), nullable=True)
