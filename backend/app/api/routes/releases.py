from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models import (
    Department,
    FinancialYear,
    FundRelease,
    GovernmentSource,
    Project,
    Scheme,
    State,
)

router = APIRouter(prefix="/releases", tags=["Fund Releases"])


@router.get("")
def list_releases(
    state_id: UUID | None = Query(default=None),
    project_id: UUID | None = Query(default=None),
    financial_year_id: UUID | None = Query(default=None),
    release_status: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    stmt = (
        select(
            FundRelease,
            FinancialYear.label,
            Project.name,
            Department.name,
            Scheme.name,
            State.name,
            GovernmentSource.name,
        )
        .join(FinancialYear, FundRelease.financial_year_id == FinancialYear.id)
        .join(Project, FundRelease.project_id == Project.id, isouter=True)
        .join(Department, FundRelease.department_id == Department.id, isouter=True)
        .join(Scheme, FundRelease.scheme_id == Scheme.id, isouter=True)
        .join(State, FundRelease.state_id == State.id, isouter=True)
        .join(GovernmentSource, FundRelease.source_id == GovernmentSource.id, isouter=True)
        .where(FundRelease.deleted_at.is_(None))
        .order_by(FundRelease.release_date.desc().nullslast())
    )
    if state_id:
        stmt = stmt.where(FundRelease.state_id == state_id)
    if project_id:
        stmt = stmt.where(FundRelease.project_id == project_id)
    if financial_year_id:
        stmt = stmt.where(FundRelease.financial_year_id == financial_year_id)
    if release_status:
        stmt = stmt.where(FundRelease.release_status == release_status)

    rows = db.execute(stmt.limit(100)).all()
    return [
        {
            "id": str(rel.id),
            "release_order_no": rel.release_order_no,
            "release_status": rel.release_status,
            "amount": float(rel.amount),
            "release_date": rel.release_date.isoformat() if rel.release_date else None,
            "financial_year": fyl,
            "project_name": pname,
            "department_name": dname,
            "scheme_name": sname,
            "state_name": stname,
            "source_name": srcname,
            "source_url": rel.source_url,
            "verification_status": rel.verification_status,
        }
        for rel, fyl, pname, dname, sname, stname, srcname in rows
    ]
