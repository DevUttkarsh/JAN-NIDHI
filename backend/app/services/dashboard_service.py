from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analytics.national_analytics import get_national_analytics_bundle
from app.analytics.utilization import compute_reconciled_financials
from app.models import Department, GovernmentSource, Project, State, SyncHistory


def get_national_dashboard(db: Session, financial_year_label: str | None = None) -> dict:
    """Assemble database-driven national dashboard overview."""
    fin = compute_reconciled_financials(db)
    analytics = get_national_analytics_bundle(db, financial_year_label=financial_year_label)

    projects_count = int(db.scalar(select(func.count(Project.id)).where(Project.deleted_at.is_(None))) or 0)
    depts_count = int(db.scalar(select(func.count(Department.id)).where(Department.deleted_at.is_(None))) or 0)
    total_states_uts = int(db.scalar(select(func.count(State.id))) or 0)
    integrated_states = int(
        db.scalar(select(func.count(State.id)).where(State.integration_status != "not_integrated")) or 0
    )
    total_sources = int(db.scalar(select(func.count(GovernmentSource.id))) or 0)
    connected_sources = int(
        db.scalar(
            select(func.count(GovernmentSource.id)).where(
                GovernmentSource.integration_status.in_(["active", "connected"])
            )
        )
        or 0
    )
    last_sync_at = db.scalar(select(func.max(GovernmentSource.last_synced_at)))

    recent_projects_rows = db.execute(
        select(Project, State.name, Department.name)
        .join(State, Project.state_id == State.id, isouter=True)
        .join(Department, Project.department_id == Department.id, isouter=True)
        .where(Project.deleted_at.is_(None))
        .order_by(Project.updated_at.desc())
        .limit(6)
    ).all()

    recent_projects = []
    for proj, state_name, dept_name in recent_projects_rows:
        pfin = compute_reconciled_financials(db, project_id=proj.id)
        recent_projects.append(
            {
                "id": str(proj.id),
                "project_code": proj.project_code,
                "name": proj.name,
                "state_name": state_name or "Central / Multi-State",
                "department_name": dept_name or "N/A",
                "status": proj.status,
                "released": float(pfin.released),
                "expenditure": float(pfin.recorded_expenditure),
                "official_physical_progress_pct": proj.official_physical_progress_pct,
                "last_synced_at": proj.last_synced_at.isoformat() if proj.last_synced_at else None,
            }
        )

    sync_rows = db.execute(
        select(SyncHistory, GovernmentSource.name, GovernmentSource.code)
        .join(GovernmentSource, SyncHistory.source_id == GovernmentSource.id)
        .order_by(SyncHistory.started_at.desc())
        .limit(6)
    ).all()
    recent_sync_activity = [
        {
            "id": str(sh.id),
            "source_name": sname,
            "source_code": scode,
            "status": sh.status,
            "records_fetched": sh.records_fetched,
            "records_inserted": sh.records_inserted,
            "started_at": sh.started_at.isoformat(),
        }
        for sh, sname, scode in sync_rows
    ]

    return {
        "total_allocated": fin.allocated,
        "total_sanctioned": fin.sanctioned,
        "total_released": fin.released,
        "total_recorded_expenditure": fin.recorded_expenditure,
        "unspent_released_funds": fin.unspent_released_balance,
        "unspent_calculable": fin.unspent_calculable,
        "unspent_note": fin.unspent_note,
        "integrated_projects_count": projects_count,
        "integrated_departments_count": depts_count,
        "integrated_states_uts_count": integrated_states,
        "total_states_uts_count": total_states_uts,
        "connected_sources_count": connected_sources,
        "total_sources_count": total_sources,
        "last_sync_at": last_sync_at,
        "data_freshness_label": "Synced within 24h" if last_sync_at else "Awaiting initial sync",
        "state_comparison": analytics["state_comparison"],
        "department_expenditure": analytics["department_expenditure"],
        "scheme_expenditure": analytics["scheme_expenditure"],
        "project_status_distribution": analytics["project_status_distribution"],
        "financial_year_comparison": analytics["financial_year_comparison"],
        "recent_projects": recent_projects,
        "recent_sync_activity": recent_sync_activity,
    }
