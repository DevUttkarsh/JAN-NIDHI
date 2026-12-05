from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analytics.utilization import compute_reconciled_financials
from app.models import District, Project


def get_district_analytics(db: Session, district: District) -> dict:
    """Return financial breakdown and project counts for a single district."""
    fin = compute_reconciled_financials(db, district_id=district.id)
    status_rows = db.execute(
        select(Project.status, func.count(Project.id))
        .where(Project.district_id == district.id, Project.deleted_at.is_(None))
        .group_by(Project.status)
    ).all()
    return {
        "district_id": str(district.id),
        "district_name": district.name,
        "financials": fin,
        "status_distribution": [{"status": s, "count": int(c)} for s, c in status_rows],
    }
