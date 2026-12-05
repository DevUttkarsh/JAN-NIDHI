from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analytics.utilization import compute_reconciled_financials
from app.database.connection import get_db
from app.models import Department, GovernmentLevel, GovernmentSource, Project, Scheme, State

router = APIRouter(prefix="/schemes", tags=["Schemes"])


@router.get("")
def list_schemes(
    state_id: UUID | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Scheme, Department.name, GovernmentLevel.name, State.name, GovernmentSource.name)
        .join(Department, Scheme.department_id == Department.id)
        .join(GovernmentLevel, Scheme.government_level_id == GovernmentLevel.id)
        .join(State, Scheme.state_id == State.id, isouter=True)
        .join(GovernmentSource, Scheme.source_id == GovernmentSource.id, isouter=True)
        .where(Scheme.deleted_at.is_(None))
        .order_by(Scheme.name)
    )
    if state_id:
        stmt = stmt.where(Scheme.state_id == state_id)
    if department_id:
        stmt = stmt.where(Scheme.department_id == department_id)
    if search:
        stmt = stmt.where((Scheme.name.ilike(f"%{search}%")) | (Scheme.scheme_code.ilike(f"%{search}%")))

    rows = db.execute(stmt).all()
    items = []
    for sch, dept_name, lvl_name, st_name, src_name in rows:
        fin = compute_reconciled_financials(db, scheme_id=sch.id)
        projects_cnt = int(
            db.scalar(
                select(func.count(Project.id)).where(Project.scheme_id == sch.id, Project.deleted_at.is_(None))
            )
            or 0
        )
        items.append(
            {
                "id": str(sch.id),
                "name": sch.name,
                "scheme_code": sch.scheme_code,
                "department_id": str(sch.department_id),
                "department_name": dept_name,
                "government_level": lvl_name,
                "state_name": st_name or "All India",
                "geographical_coverage": sch.geographical_coverage,
                "description": sch.description,
                "financial_year_label": sch.financial_year_label,
                "projects_count": projects_cnt,
                "allocated": float(fin.allocated),
                "sanctioned": float(fin.sanctioned),
                "released": float(fin.released),
                "recorded_expenditure": float(fin.recorded_expenditure),
                "source_name": src_name,
                "source_url": sch.source_url,
            }
        )
    return items


@router.get("/{scheme_id}")
def get_scheme_detail(scheme_id: UUID, db: Session = Depends(get_db)):
    sch = db.get(Scheme, scheme_id)
    if not sch or sch.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Scheme not found")
    dept = db.get(Department, sch.department_id)
    lvl = db.get(GovernmentLevel, sch.government_level_id)
    src = db.get(GovernmentSource, sch.source_id) if sch.source_id else None
    fin = compute_reconciled_financials(db, scheme_id=sch.id)
    projects = list(
        db.scalars(select(Project).where(Project.scheme_id == sch.id, Project.deleted_at.is_(None))).all()
    )
    return {
        "id": str(sch.id),
        "name": sch.name,
        "scheme_code": sch.scheme_code,
        "department_name": dept.name if dept else None,
        "government_level": lvl.name if lvl else None,
        "geographical_coverage": sch.geographical_coverage,
        "description": sch.description,
        "financial_year_label": sch.financial_year_label,
        "financials": fin,
        "source_name": src.name if src else None,
        "source_url": sch.source_url,
        "projects": [
            {
                "id": str(p.id),
                "project_code": p.project_code,
                "name": p.name,
                "status": p.status,
                "official_physical_progress_pct": p.official_physical_progress_pct,
            }
            for p in projects
        ],
    }
