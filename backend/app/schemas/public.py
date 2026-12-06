from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class FinancialBreakdownSchema(BaseModel):
    """Strictly separates financial categories; unspent is None when not reliably calculable."""

    allocated: Decimal = Decimal("0.00")
    sanctioned: Decimal = Decimal("0.00")
    released: Decimal = Decimal("0.00")
    recorded_expenditure: Decimal = Decimal("0.00")
    adjustments: Decimal = Decimal("0.00")
    unspent_released_balance: Decimal | None = None
    unspent_calculable: bool = False
    unspent_note: str | None = None
    financial_utilization_pct: float | None = None


class StateSummarySchema(BaseModel):
    id: UUID
    name: str
    slug: str
    code: str
    entity_type: str
    capital: str | None
    latitude: float | None
    longitude: float | None
    integration_status: str
    departments_count: int = 0
    schemes_count: int = 0
    projects_count: int = 0
    financials: FinancialBreakdownSchema


class DistrictSummarySchema(BaseModel):
    id: UUID
    state_id: UUID
    state_name: str
    name: str
    slug: str
    lgd_code: str | None
    latitude: float | None
    longitude: float | None
    integration_status: str
    projects_count: int = 0
    released: Decimal = Decimal("0.00")
    recorded_expenditure: Decimal = Decimal("0.00")


class DashboardOverviewSchema(BaseModel):
    total_allocated: Decimal
    total_sanctioned: Decimal
    total_released: Decimal
    total_recorded_expenditure: Decimal
    unspent_released_funds: Decimal | None
    unspent_calculable: bool
    unspent_note: str
    integrated_projects_count: int
    integrated_departments_count: int
    integrated_states_uts_count: int
    total_states_uts_count: int
    connected_sources_count: int
    total_sources_count: int
    last_sync_at: datetime | None
    data_freshness_label: str
    state_comparison: list[dict]
    department_expenditure: list[dict]
    scheme_expenditure: list[dict]
    project_status_distribution: list[dict]
    financial_year_comparison: list[dict]
    recent_projects: list[dict]
    recent_sync_activity: list[dict]


class FeedbackCreateRequest(BaseModel):
    citizen_name: str | None = Field(default=None, max_length=160)
    citizen_email: EmailStr | None = None
    category: str = Field(default="general", pattern="^(general|missing_data|discrepancy_report|suggestion)$")
    state_id: UUID | None = None
    project_id: UUID | None = None
    subject: str = Field(min_length=4, max_length=255)
    message: str = Field(min_length=10, max_length=5000)


class ProjectMapMarkerSchema(BaseModel):
    id: UUID
    project_code: str
    name: str
    category: str
    status: str
    department_name: str
    scheme_name: str | None = None
    state_name: str
    district_name: str | None
    latitude: float
    longitude: float
    coordinate_source: str | None
    sanctioned: Decimal
    released: Decimal
    recorded_expenditure: Decimal
    official_physical_progress_pct: float | None
    evidence_count: int = 0
    primary_evidence_title: str | None = None
    primary_evidence_excerpt: str | None = None
    source_url: str | None = None
    last_synced_at: datetime | None


class DocumentItemSchema(BaseModel):
    id: UUID
    title: str
    document_type: str
    project_id: UUID | None
    project_name: str | None = None
    scheme_name: str | None = None
    department_name: str | None = None
    state_name: str | None = None
    file_url: str
    mime_type: str
    published_date: date | None
    extracted_text: str | None = None
    verification_status: str
    source_name: str | None = None
    source_url: str | None = None
