from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analytics.utilization import compute_reconciled_financials
from app.models import (
    Department,
    FinancialYear,
    FundAllocation,
    FundRelease,
    FundSanction,
    GovernmentSource,
    Project,
    Scheme,
    State,
)


def get_fund_tracker_records(
    db: Session,
    *,
    state_id: UUID | None = None,
    district_id: UUID | None = None,
    department_id: UUID | None = None,
    scheme_id: UUID | None = None,
    project_id: UUID | None = None,
    financial_year_id: UUID | None = None,
    release_status: str | None = None,
) -> dict:
    """Return separated financial categories and line-item records for Fund Tracker."""
    summary = compute_reconciled_financials(
        db,
        state_id=state_id,
        district_id=district_id,
        department_id=department_id,
        scheme_id=scheme_id,
        project_id=project_id,
        financial_year_id=financial_year_id,
    )

    def _query_category(model, category_label: str):
        stmt = (
            select(
                model,
                FinancialYear.label,
                Project.name,
                Department.name,
                Scheme.name,
                State.name,
                GovernmentSource.name,
            )
            .join(FinancialYear, model.financial_year_id == FinancialYear.id)
            .join(Project, model.project_id == Project.id, isouter=True)
            .join(Department, model.department_id == Department.id, isouter=True)
            .join(Scheme, model.scheme_id == Scheme.id, isouter=True)
            .join(State, model.state_id == State.id, isouter=True)
            .join(GovernmentSource, model.source_id == GovernmentSource.id, isouter=True)
            .where(model.deleted_at.is_(None))
        )
        if state_id:
            stmt = stmt.where(model.state_id == state_id)
        if district_id:
            stmt = stmt.where(model.district_id == district_id)
        if department_id:
            stmt = stmt.where(model.department_id == department_id)
        if scheme_id:
            stmt = stmt.where(model.scheme_id == scheme_id)
        if project_id:
            stmt = stmt.where(model.project_id == project_id)
        if financial_year_id:
            stmt = stmt.where(model.financial_year_id == financial_year_id)
        if release_status and hasattr(model, "release_status"):
            stmt = stmt.where(model.release_status == release_status)

        rows = db.execute(stmt.limit(100)).all()
        items = []
        for rec, fy_lbl, pname, dname, sname, stname, srcname in rows:
            items.append(
                {
                    "id": str(rec.id),
                    "category": category_label,
                    "financial_year": fy_lbl,
                    "project_id": str(rec.project_id) if rec.project_id else None,
                    "project_name": pname,
                    "department_name": dname,
                    "scheme_name": sname,
                    "state_name": stname,
                    "amount": float(rec.amount),
                    "reference_no": getattr(rec, "sanction_order_no", None) or getattr(rec, "release_order_no", None),
                    "release_status": getattr(rec, "release_status", None),
                    "source_name": srcname,
                    "source_url": rec.source_url,
                    "verification_status": rec.verification_status,
                }
            )
        return items

    return {
        "summary": {
            "allocated": summary.allocated,
            "sanctioned": summary.sanctioned,
            "released": summary.released,
            "recorded_expenditure": summary.recorded_expenditure,
            "adjustments": summary.adjustments,
            "unspent_released_balance": summary.unspent_released_balance,
            "unspent_calculable": summary.unspent_calculable,
            "unspent_note": summary.unspent_note,
        },
        "allocations": _query_category(FundAllocation, "Budget Allocation"),
        "sanctions": _query_category(FundSanction, "Financial Sanction"),
        "releases": _query_category(FundRelease, "Fund Release"),
    }
