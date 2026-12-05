from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analytics.state_analytics import get_state_analytics
from app.analytics.utilization import compute_reconciled_financials
from app.models import Department, District, GovernmentSource, Project, Scheme, State


def list_states_with_summary(db: Session, entity_type: str | None = None, search: str | None = None) -> list[dict]:
    stmt = select(State).order_by(State.entity_type, State.name)
    if entity_type:
        stmt = stmt.where(State.entity_type == entity_type)
    if search:
        stmt = stmt.where(State.name.ilike(f"%{search}%"))

    states = list(db.scalars(stmt).all())
    results: list[dict] = []
    for st in states:
        fin = compute_reconciled_financials(db, state_id=st.id)
        dept_cnt = int(
            db.scalar(
                select(func.count(Department.id)).where(Department.state_id == st.id, Department.deleted_at.is_(None))
            )
            or 0
        )
        scheme_cnt = int(
            db.scalar(select(func.count(Scheme.id)).where(Scheme.state_id == st.id, Scheme.deleted_at.is_(None))) or 0
        )
        proj_cnt = int(
            db.scalar(select(func.count(Project.id)).where(Project.state_id == st.id, Project.deleted_at.is_(None))) or 0
        )
        results.append(
            {
                "id": st.id,
                "name": st.name,
                "slug": st.slug,
                "code": st.code,
                "entity_type": st.entity_type,
                "capital": st.capital,
                "latitude": st.latitude,
                "longitude": st.longitude,
                "integration_status": st.integration_status,
                "departments_count": dept_cnt,
                "schemes_count": scheme_cnt,
                "projects_count": proj_cnt,
                "financials": {
                    "allocated": fin.allocated,
                    "sanctioned": fin.sanctioned,
                    "released": fin.released,
                    "recorded_expenditure": fin.recorded_expenditure,
                    "adjustments": fin.adjustments,
                    "unspent_released_balance": fin.unspent_released_balance,
                    "unspent_calculable": fin.unspent_calculable,
                    "unspent_note": fin.unspent_note,
                    "financial_utilization_pct": fin.financial_utilization_pct,
                },
            }
        )
    return results


def get_state_detail(db: Session, slug_or_code: str) -> dict | None:
    st = db.scalar(
        select(State).where((State.slug == slug_or_code.lower()) | (State.code == slug_or_code.upper()))
    )
    if not st:
        return None

    analytics = get_state_analytics(db, st)
    fin = analytics["financials"]
    departments = list(
        db.scalars(select(Department).where(Department.state_id == st.id, Department.deleted_at.is_(None))).all()
    )
    schemes = list(
        db.scalars(select(Scheme).where(Scheme.state_id == st.id, Scheme.deleted_at.is_(None))).all()
    )
    projects = list(
        db.scalars(select(Project).where(Project.state_id == st.id, Project.deleted_at.is_(None))).all()
    )
    sources = list(db.scalars(select(GovernmentSource).where(GovernmentSource.state_id == st.id)).all())

    return {
        "id": str(st.id),
        "name": st.name,
        "slug": st.slug,
        "code": st.code,
        "lgd_code": st.lgd_code,
        "entity_type": st.entity_type,
        "capital": st.capital,
        "latitude": st.latitude,
        "longitude": st.longitude,
        "integration_status": st.integration_status,
        "integration_label": "Not integrated" if st.integration_status == "not_integrated" else st.integration_status.replace("_", " ").title(),
        "financials": {
            "allocated": fin.allocated,
            "sanctioned": fin.sanctioned,
            "released": fin.released,
            "recorded_expenditure": fin.recorded_expenditure,
            "adjustments": fin.adjustments,
            "unspent_released_balance": fin.unspent_released_balance,
            "unspent_calculable": fin.unspent_calculable,
            "unspent_note": fin.unspent_note,
            "financial_utilization_pct": fin.financial_utilization_pct,
        },
        "districts": analytics["district_stats"],
        "departments": [{"id": str(d.id), "name": d.name, "code": d.code} for d in departments],
        "schemes": [{"id": str(s.id), "name": s.name, "scheme_code": s.scheme_code} for s in schemes],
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
        "connected_sources": [
            {
                "id": str(src.id),
                "name": src.name,
                "code": src.code,
                "integration_status": src.integration_status,
                "last_synced_at": src.last_synced_at.isoformat() if src.last_synced_at else None,
            }
            for src in sources
        ],
        "last_synced_at": max((s.last_synced_at for s in sources if s.last_synced_at), default=None),
    }


def list_districts(db: Session, state_id=None) -> list[dict]:
    stmt = select(District, State.name).join(State, District.state_id == State.id).order_by(State.name, District.name)
    if state_id:
        stmt = stmt.where(District.state_id == state_id)
    rows = db.execute(stmt).all()
    out = []
    for dist, st_name in rows:
        fin = compute_reconciled_financials(db, district_id=dist.id)
        pcount = int(
            db.scalar(
                select(func.count(Project.id)).where(Project.district_id == dist.id, Project.deleted_at.is_(None))
            )
            or 0
        )
        out.append(
            {
                "id": dist.id,
                "state_id": dist.state_id,
                "state_name": st_name,
                "name": dist.name,
                "slug": dist.slug,
                "lgd_code": dist.lgd_code,
                "latitude": dist.latitude,
                "longitude": dist.longitude,
                "integration_status": dist.integration_status,
                "projects_count": pcount,
                "released": fin.released,
                "recorded_expenditure": fin.recorded_expenditure,
            }
        )
    return out
