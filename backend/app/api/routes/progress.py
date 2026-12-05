from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analytics.utilization import compute_reconciled_financials
from app.database.connection import get_db
from app.models import Department, Project, ProjectMilestone, State

router = APIRouter(prefix="/progress", tags=["Project Progress"])


@router.get("")
def list_project_progress(db: Session = Depends(get_db)):
    rows = db.execute(
        select(Project, State.name, Department.name)
        .join(State, Project.state_id == State.id, isouter=True)
        .join(Department, Project.department_id == Department.id, isouter=True)
        .where(Project.deleted_at.is_(None))
        .order_by(Project.updated_at.desc())
    ).all()

    items = []
    for proj, st_name, dept_name in rows:
        fin = compute_reconciled_financials(db, project_id=proj.id)
        milestones = list(
            db.scalars(select(ProjectMilestone).where(ProjectMilestone.project_id == proj.id)).all()
        )
        items.append(
            {
                "project_id": str(proj.id),
                "project_code": proj.project_code,
                "project_name": proj.name,
                "state_name": st_name,
                "department_name": dept_name,
                "status": proj.status,
                "official_physical_progress_pct": proj.official_physical_progress_pct,
                "financial_utilization_pct": fin.financial_utilization_pct,
                "physical_progress_reported_at": proj.physical_progress_reported_at.isoformat()
                if proj.physical_progress_reported_at
                else None,
                "milestones": [
                    {
                        "title": m.title,
                        "status": m.status,
                        "weight_pct": m.weight_pct,
                        "target_date": m.target_date.isoformat() if m.target_date else None,
                        "completed_date": m.completed_date.isoformat() if m.completed_date else None,
                    }
                    for m in milestones
                ],
                "separation_note": "Official physical work progress is reported independently from financial utilization.",
            }
        )
    return items
