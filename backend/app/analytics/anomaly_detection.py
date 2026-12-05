from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analytics.utilization import compute_reconciled_financials
from app.models import Project


def detect_utilization_progress_gaps(db: Session) -> list[dict]:
    """Identify projects where financial utilization significantly diverges from reported physical progress.

    Note: Divergence is surfaced purely as a neutral data-quality / review indicator, not an accusation.
    """
    projects = list(db.scalars(select(Project).where(Project.deleted_at.is_(None))).all())
    findings: list[dict] = []
    for p in projects:
        fin = compute_reconciled_financials(db, project_id=p.id)
        if fin.financial_utilization_pct is not None and p.official_physical_progress_pct is not None:
            gap = round(fin.financial_utilization_pct - p.official_physical_progress_pct, 2)
            if abs(gap) >= 20.0:
                findings.append(
                    {
                        "project_id": str(p.id),
                        "project_code": p.project_code,
                        "project_name": p.name,
                        "financial_utilization_pct": fin.financial_utilization_pct,
                        "official_physical_progress_pct": p.official_physical_progress_pct,
                        "gap_percentage_points": gap,
                        "note": "Financial utilization and physical progress differ by >= 20 percentage points; flagged for reviewer context check.",
                    }
                )
    return findings
