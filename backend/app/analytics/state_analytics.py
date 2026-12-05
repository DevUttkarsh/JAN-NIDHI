from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analytics.utilization import compute_reconciled_financials
from app.models import District, Project, State


def get_state_analytics(db: Session, state: State) -> dict:
    """Return district breakdown and project metrics for a specific State or UT."""
    fin = compute_reconciled_financials(db, state_id=state.id)
    districts = list(db.scalars(select(District).where(District.state_id == state.id).order_by(District.name)).all())
    district_stats = []
    for dist in districts:
        dfin = compute_reconciled_financials(db, district_id=dist.id)
        pcount = int(
            db.scalar(
                select(func.count(Project.id)).where(Project.district_id == dist.id, Project.deleted_at.is_(None))
            )
            or 0
        )
        district_stats.append(
            {
                "district_id": str(dist.id),
                "district_name": dist.name,
                "slug": dist.slug,
                "projects_count": pcount,
                "released": float(dfin.released),
                "expenditure": float(dfin.recorded_expenditure),
            }
        )
    return {
        "state": state.name,
        "integration_status": state.integration_status,
        "financials": fin,
        "district_stats": district_stats,
    }
