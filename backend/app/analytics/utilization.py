from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    Expenditure,
    FinancialAdjustment,
    FundAllocation,
    FundRelease,
    FundSanction,
)


@dataclass
class FinancialSummary:
    allocated: Decimal
    sanctioned: Decimal
    released: Decimal
    recorded_expenditure: Decimal
    adjustments: Decimal
    unspent_released_balance: Decimal | None
    unspent_calculable: bool
    unspent_note: str
    financial_utilization_pct: float | None


def compute_reconciled_financials(
    db: Session,
    *,
    state_id: UUID | None = None,
    district_id: UUID | None = None,
    department_id: UUID | None = None,
    scheme_id: UUID | None = None,
    project_id: UUID | None = None,
    financial_year_id: UUID | None = None,
) -> FinancialSummary:
    """Compute separated financial totals and adjustment-aware unspent balance where supported.

    Unspent released balance is calculated only across matched (project_id, financial_year_id, source_id)
    pairs that contain both release and expenditure provenance without cross-source duplication.
    """

    def _apply_filters(stmt, model):
        stmt = stmt.where(model.deleted_at.is_(None))
        if state_id and hasattr(model, "state_id"):
            stmt = stmt.where(model.state_id == state_id)
        if district_id and hasattr(model, "district_id"):
            stmt = stmt.where(model.district_id == district_id)
        if department_id and hasattr(model, "department_id"):
            stmt = stmt.where(model.department_id == department_id)
        if scheme_id and hasattr(model, "scheme_id"):
            stmt = stmt.where(model.scheme_id == scheme_id)
        if project_id and hasattr(model, "project_id"):
            stmt = stmt.where(model.project_id == project_id)
        if financial_year_id and hasattr(model, "financial_year_id"):
            stmt = stmt.where(model.financial_year_id == financial_year_id)
        return stmt

    allocated = Decimal(
        db.scalar(_apply_filters(select(func.coalesce(func.sum(FundAllocation.amount), 0)), FundAllocation)) or 0
    )
    sanctioned = Decimal(
        db.scalar(_apply_filters(select(func.coalesce(func.sum(FundSanction.amount), 0)), FundSanction)) or 0
    )
    released = Decimal(
        db.scalar(_apply_filters(select(func.coalesce(func.sum(FundRelease.amount), 0)), FundRelease)) or 0
    )
    expenditure = Decimal(
        db.scalar(_apply_filters(select(func.coalesce(func.sum(Expenditure.amount), 0)), Expenditure)) or 0
    )

    adj_stmt = select(func.coalesce(func.sum(FinancialAdjustment.amount), 0)).where(
        FinancialAdjustment.deleted_at.is_(None)
    )
    if project_id:
        adj_stmt = adj_stmt.where(FinancialAdjustment.project_id == project_id)
    if scheme_id:
        adj_stmt = adj_stmt.where(FinancialAdjustment.scheme_id == scheme_id)
    if financial_year_id:
        adj_stmt = adj_stmt.where(FinancialAdjustment.financial_year_id == financial_year_id)
    adjustments = Decimal(db.scalar(adj_stmt) or 0)

    # Strict reconciliation check: compute unspent per (project_id, financial_year_id, source_id)
    rel_groups = db.execute(
        _apply_filters(
            select(
                FundRelease.project_id,
                FundRelease.financial_year_id,
                FundRelease.source_id,
                func.coalesce(func.sum(FundRelease.amount), 0),
            ),
            FundRelease,
        ).group_by(FundRelease.project_id, FundRelease.financial_year_id, FundRelease.source_id)
    ).all()

    exp_groups = db.execute(
        _apply_filters(
            select(
                Expenditure.project_id,
                Expenditure.financial_year_id,
                Expenditure.source_id,
                func.coalesce(func.sum(Expenditure.amount), 0),
            ),
            Expenditure,
        ).group_by(Expenditure.project_id, Expenditure.financial_year_id, Expenditure.source_id)
    ).all()

    rel_map = {(p, fy, src): Decimal(amt) for p, fy, src, amt in rel_groups if p is not None and src is not None}
    exp_map = {(p, fy, src): Decimal(amt) for p, fy, src, amt in exp_groups if p is not None and src is not None}

    matched_keys = set(rel_map.keys()) & set(exp_map.keys())
    if matched_keys and len(matched_keys) == len(rel_map):
        matched_rel = sum((rel_map[k] for k in matched_keys), Decimal("0.00"))
        matched_exp = sum((exp_map[k] for k in matched_keys), Decimal("0.00"))
        unspent = matched_rel - matched_exp - adjustments
        util_pct = round(float((matched_exp / matched_rel) * 100), 2) if matched_rel > 0 else None
        return FinancialSummary(
            allocated=allocated,
            sanctioned=sanctioned,
            released=released,
            recorded_expenditure=expenditure,
            adjustments=adjustments,
            unspent_released_balance=unspent,
            unspent_calculable=True,
            unspent_note="Calculated from matched (project, financial year, source) release, expenditure, and adjustment records.",
            financial_utilization_pct=util_pct,
        )

    return FinancialSummary(
        allocated=allocated,
        sanctioned=sanctioned,
        released=released,
        recorded_expenditure=expenditure,
        adjustments=adjustments,
        unspent_released_balance=None,
        unspent_calculable=False,
        unspent_note="Unspent balance omitted: insufficient reconciled release/expenditure source linkage for this slice.",
        financial_utilization_pct=round(float((expenditure / released) * 100), 2) if released > 0 and matched_keys else None,
    )
