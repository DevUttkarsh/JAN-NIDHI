from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analytics.utilization import compute_reconciled_financials
from app.database.connection import get_db
from app.models import Department, GovernmentLevel, GovernmentSource, Project, Scheme, State

router = APIRouter(prefix="/departments", tags=["Departments"])


@router.get("")
def list_departments(
    state_id: UUID | None = Query(default=None),
    government_level_code: str | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    stmt = (
        select(Department, GovernmentLevel.name, GovernmentLevel.code, State.name, GovernmentSource.name)
        .join(GovernmentLevel, Department.government_level_id == GovernmentLevel.id)
        .join(State, Department.state_id == State.id, isouter=True)
        .join(GovernmentSource, Department.source_id == GovernmentSource.id, isouter=True)
        .where(Department.deleted_at.is_(None))
        .order_by(Department.name)
    )
    if state_id:
        stmt = stmt.where(Department.state_id == state_id)
    if government_level_code:
        stmt = stmt.where(GovernmentLevel.code == government_level_code)
    if search:
        stmt = stmt.where(Department.name.ilike(f"%{search}%"))

    rows = db.execute(stmt).all()
    items = []
    for dept, lvl_name, lvl_code, st_name, src_name in rows:
        fin = compute_reconciled_financials(db, department_id=dept.id)
        schemes_cnt = int(
            db.scalar(
                select(func.count(Scheme.id)).where(Scheme.department_id == dept.id, Scheme.deleted_at.is_(None))
            )
            or 0
        )
        projects_cnt = int(
            db.scalar(
                select(func.count(Project.id)).where(Project.department_id == dept.id, Project.deleted_at.is_(None))
            )
            or 0
        )
        items.append(
            {
                "id": str(dept.id),
                "name": dept.name,
                "code": dept.code,
                "description": dept.description,
                "government_level": lvl_name,
                "government_level_code": lvl_code,
                "state_name": st_name or "Central / All India",
                "schemes_count": schemes_cnt,
                "projects_count": projects_cnt,
                "released": float(fin.released),
                "recorded_expenditure": float(fin.recorded_expenditure),
                "source_name": src_name,
                "source_url": dept.source_url,
            }
        )
    return items
