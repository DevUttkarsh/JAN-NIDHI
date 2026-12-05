import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin, utcnow


class RawApiRecord(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Immutable raw payload fetched from an external government API or open dataset."""

    __tablename__ = "raw_api_records"

    source_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("government_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    external_record_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    endpoint_url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    payload_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    raw_payload: Mapped[dict] = mapped_column(JSON, nullable=False)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)


class SourceMapping(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Maps source-specific fields and external IDs to canonical JAN NIDHI entities."""

    __tablename__ = "source_mappings"

    source_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("government_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    external_id: Mapped[str] = mapped_column(String(255), nullable=False)
    internal_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    field_mapping_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class SyncHistory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Tracks every synchronization job execution."""

    __tablename__ = "sync_history"

    source_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("government_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    connector_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("api_connectors.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # started | success | partial | failed | skipped
    records_fetched: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    records_inserted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    records_updated: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    records_failed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class DataQualityReport(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Automated quality, completeness, and reconciliation checks."""

    __tablename__ = "data_quality_reports"

    source_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("government_sources.id", ondelete="SET NULL"), nullable=True, index=True
    )
    severity: Mapped[str] = mapped_column(String(32), default="warning", nullable=False)  # info | warning | critical
    category: Mapped[str] = mapped_column(String(64), nullable=False)  # missing_coordinates | unverified | reconciliation_gap
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="open", nullable=False)  # open | acknowledged | resolved


class VerificationRecord(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Reviewer notes & verification status changes without altering original source records."""

    __tablename__ = "verification_records"

    entity_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    entity_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), nullable=False, index=True)
    reviewer_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    previous_status: Mapped[str | None] = mapped_column(String(50), nullable=True)
    new_status: Mapped[str] = mapped_column(String(50), nullable=False)  # verified | flagged | under_review | unverified
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    discrepancy_flag: Mapped[bool] = mapped_column(default=False, nullable=False)
