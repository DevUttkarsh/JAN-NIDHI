from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analytics.utilization import compute_reconciled_financials
from app.models import (
    Department,
    Expenditure,
    FinancialYear,
    FundRelease,
    Project,
    Scheme,
    State,
)


def get_national_analytics_bundle(db: Session, financial_year_label: str | None = None) -> dict:
    """Compute chart-ready national analytics with explicit source and FY metadata."""
    fy = None
    if financial_year_label:
        fy = db.scalar(select(FinancialYear).where(FinancialYear.label == financial_year_label))
    fy_id = fy.id if fy else None
    fy_scope = fy.label if fy else "All Recorded Financial Years"

    # State-wise release & expenditure
    states = list(db.scalars(select(State).where(State.integration_status != "not_integrated").order_by(State.name)).all())
    state_comparison = []
    for st in states:
        fin = compute_reconciled_financials(db, state_id=st.id, financial_year_id=fy_id)
        state_comparison.append(
            {
                "state_id": str(st.id),
                "state_name": st.name,
                "state_code": st.code,
                "released": float(fin.released),
                "expenditure": float(fin.recorded_expenditure),
                "sanctioned": float(fin.sanctioned),
                "unspent": float(fin.unspent_released_balance) if fin.unspent_released_balance is not None else None,
            }
        )

    # Department-wise expenditure
    dept_rows = db.execute(
        select(Department.id, Department.name, Department.code, func.coalesce(func.sum(Expenditure.amount), 0))
        .join(Expenditure, Expenditure.department_id == Department.id)
        .where(Department.deleted_at.is_(None), Expenditure.deleted_at.is_(None))
        .where(Expenditure.financial_year_id == fy_id if fy_id else True)
        .group_by(Department.id, Department.name, Department.code)
        .order_by(func.sum(Expenditure.amount).desc())
    ).all()
    department_expenditure = [
        {"department_id": str(did), "department": dname, "code": dcode, "expenditure": float(amt)}
        for did, dname, dcode, amt in dept_rows
    ]

    # Scheme-wise expenditure
    scheme_rows = db.execute(
        select(Scheme.id, Scheme.name, Scheme.scheme_code, func.coalesce(func.sum(Expenditure.amount), 0))
        .join(Expenditure, Expenditure.scheme_id == Scheme.id)
        .where(Scheme.deleted_at.is_(None), Expenditure.deleted_at.is_(None))
        .where(Expenditure.financial_year_id == fy_id if fy_id else True)
        .group_by(Scheme.id, Scheme.name, Scheme.scheme_code)
        .order_by(func.sum(Expenditure.amount).desc())
    ).all()
    scheme_expenditure = [
        {"scheme_id": str(sid), "scheme": sname, "code": scode, "expenditure": float(amt)}
        for sid, sname, scode, amt in scheme_rows
    ]

    # Project status distribution
    status_rows = db.execute(
        select(Project.status, func.count(Project.id))
        .where(Project.deleted_at.is_(None))
        .group_by(Project.status)
    ).all()
    project_status_distribution = [{"status": st, "count": int(cnt)} for st, cnt in status_rows]

    # Financial-year comparisons
    fys = list(db.scalars(select(FinancialYear).order_by(FinancialYear.start_date)).all())
    fy_comparison = []
    for fy_item in fys:
        rel_sum = Decimal(
            db.scalar(
                select(func.coalesce(func.sum(FundRelease.amount), 0)).where(
                    FundRelease.financial_year_id == fy_item.id, FundRelease.deleted_at.is_(None)
                )
            )
            or 0
        )
        exp_sum = Decimal(
            db.scalar(
                select(func.coalesce(func.sum(Expenditure.amount), 0)).where(
                    Expenditure.financial_year_id == fy_item.id, Expenditure.deleted_at.is_(None)
                )
            )
            or 0
        )
        if rel_sum > 0 or exp_sum > 0:
            fy_comparison.append(
                {
                    "financial_year": fy_item.label,
                    "released": float(rel_sum),
                    "expenditure": float(exp_sum),
                }
            )

    return {
        "financial_year": fy_scope,
        "source_note": "Aggregated from connected JAN NIDHI sources (data.gov.in, PAIMANA, State IFMS pilots, eGramSwaraj).",
        "coverage_note": f"{len(states)} integrated States/UTs with active project datasets; remaining States/UTs marked 'Not integrated'.",
        "state_comparison": state_comparison,
        "department_expenditure": department_expenditure,
        "scheme_expenditure": scheme_expenditure,
        "project_status_distribution": project_status_distribution,
        "financial_year_comparison": fy_comparison,
    }
