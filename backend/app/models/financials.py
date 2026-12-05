import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Index, Numeric, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base
from app.models.mixins import (
    SoftDeleteMixin,
    SourceTraceabilityMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)


class FinancialYear(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "financial_years"

    label: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)  # e.g. "2024-25"
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    is_current: Mapped[bool] = mapped_column(default=False, nullable=False)


class FundAllocation(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, SourceTraceabilityMixin, Base):
    """Budget allocation records (kept strictly separate from sanctions, releases, and expenditure)."""

    __tablename__ = "fund_allocations"
    __table_args__ = (
        UniqueConstraint("source_id", "external_record_id", name="uq_allocation_source_ext"),
        Index("ix_allocations_fy_dept", "financial_year_id", "department_id"),
    )

    financial_year_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("financial_years.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    department_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True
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
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
    allocation_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)


class FundSanction(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, SourceTraceabilityMixin, Base):
    """Administrative or financial sanction records."""

    __tablename__ = "fund_sanctions"
    __table_args__ = (
        UniqueConstraint("source_id", "external_record_id", name="uq_sanction_source_ext"),
        Index("ix_sanctions_fy_project", "financial_year_id", "project_id"),
    )

    financial_year_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("financial_years.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    department_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True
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
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True
    )
    sanction_order_no: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
    sanction_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)


class FundRelease(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, SourceTraceabilityMixin, Base):
    """Actual fund release / disbursement order records."""

    __tablename__ = "fund_releases"
    __table_args__ = (
        UniqueConstraint("source_id", "external_record_id", name="uq_release_source_ext"),
        Index("ix_releases_fy_project", "financial_year_id", "project_id"),
    )

    financial_year_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("financial_years.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    department_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True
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
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True
    )
    release_order_no: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    release_status: Mapped[str] = mapped_column(String(50), default="released", nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
    release_date: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)


class Expenditure(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, SourceTraceabilityMixin, Base):
    """Officially recorded expenditure entries."""

    __tablename__ = "expenditures"
    __table_args__ = (
        UniqueConstraint("source_id", "external_record_id", name="uq_expenditure_source_ext"),
        Index("ix_expenditures_fy_project", "financial_year_id", "project_id"),
    )

    financial_year_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("financial_years.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    department_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True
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
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True
    )
    expenditure_category: Mapped[str] = mapped_column(String(100), default="works", nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), default="INR", nullable=False)
    record_date: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    voucher_number: Mapped[str | None] = mapped_column(String(120), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class FinancialAdjustment(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, SourceTraceabilityMixin, Base):
    """Refunds, surrenders, re-appropriations, and audit adjustments."""

    __tablename__ = "financial_adjustments"
    __table_args__ = (UniqueConstraint("source_id", "external_record_id", name="uq_adjustment_source_ext"),)

    financial_year_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("financial_years.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True
    )
    scheme_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True, index=True
    )
    adjustment_type: Mapped[str] = mapped_column(String(50), nullable=False)  # refund | surrender | correction
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    adjustment_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
