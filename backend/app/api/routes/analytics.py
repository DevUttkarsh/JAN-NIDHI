from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analytics.anomaly_detection import detect_utilization_progress_gaps
from app.analytics.national_analytics import get_national_analytics_bundle
from app.database.connection import get_db
from app.models import District, Project, State

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("")
def get_analytics(financial_year: str | None = Query(default=None), db: Session = Depends(get_db)):
    bundle = get_national_analytics_bundle(db, financial_year_label=financial_year)

    dist_rows = db.execute(
        select(District.name, State.name, func.count(Project.id))
        .join(State, District.state_id == State.id)
        .join(Project, Project.district_id == District.id, isouter=True)
        .group_by(District.name, State.name)
        .order_by(func.count(Project.id).desc())
    ).all()

    bundle["district_project_distribution"] = [
        {"district": dname, "state": sname, "projects": int(cnt)} for dname, sname, cnt in dist_rows
    ]
    bundle["utilization_vs_progress_observations"] = detect_utilization_progress_gaps(db)
    return bundle
