from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.analytics.national_analytics import get_national_analytics_bundle
from app.analytics.utilization import compute_reconciled_financials
from app.models import (
    Contractor,
    District,
    GovernmentSource,
    Project,
    ProjectContract,
    Scheme,
    State,
)


def query_structured_transparency_data(db: Session, user_query: str) -> dict:
    """Execute safe, parameterized ORM lookups tailored to citizen civic queries."""
    q_lower = user_query.lower()
    context: dict = {"matched_entities": [], "citations": []}

    # Check integrated states
    all_states = list(db.scalars(select(State).order_by(State.name)).all())
    integrated_states = [s for s in all_states if s.integration_status != "not_integrated"]
    matched_state = next((s for s in all_states if s.name.lower() in q_lower), None)

    if matched_state:
        sfin = compute_reconciled_financials(db, state_id=matched_state.id)
        projs = list(
            db.scalars(
                select(Project).where(Project.state_id == matched_state.id, Project.deleted_at.is_(None)).limit(10)
            ).all()
        )
        context["state_detail"] = {
            "name": matched_state.name,
            "integration_status": matched_state.integration_status,
            "allocated": float(sfin.allocated),
            "sanctioned": float(sfin.sanctioned),
            "released": float(sfin.released),
            "recorded_expenditure": float(sfin.recorded_expenditure),
            "unspent_released_balance": float(sfin.unspent_released_balance)
            if sfin.unspent_released_balance is not None
            else None,
            "projects": [
                {
                    "code": p.project_code,
                    "name": p.name,
                    "status": p.status,
                    "physical_progress_pct": p.official_physical_progress_pct,
                    "source_url": p.source_url,
                }
                for p in projs
            ],
        }
        for p in projs[:3]:
            context["citations"].append(
                {
                    "title": f"{p.project_code}: {p.name}",
                    "source_name": "JAN NIDHI Project Registry",
                    "source_url": p.source_url,
                    "record_type": "project",
                    "record_id": str(p.id),
                    "last_synced_at": p.last_synced_at.isoformat() if p.last_synced_at else None,
                }
            )

    # Check district mentions
    districts = list(db.scalars(select(District)).all())
    matched_district = next((d for d in districts if d.name.lower() in q_lower), None)
    if matched_district:
        dfin = compute_reconciled_financials(db, district_id=matched_district.id)
        dprojs = list(
            db.scalars(
                select(Project).where(Project.district_id == matched_district.id, Project.deleted_at.is_(None))
            ).all()
        )
        context["district_detail"] = {
            "name": matched_district.name,
            "released": float(dfin.released),
            "recorded_expenditure": float(dfin.recorded_expenditure),
            "projects": [
                {
                    "code": p.project_code,
                    "name": p.name,
                    "status": p.status,
                    "physical_progress_pct": p.official_physical_progress_pct,
                }
                for p in dprojs
            ],
        }

    # Check scheme mentions
    schemes = list(db.scalars(select(Scheme).where(Scheme.deleted_at.is_(None))).all())
    matched_scheme = next(
        (s for s in schemes if s.name.lower() in q_lower or (s.scheme_code and s.scheme_code.lower() in q_lower)),
        None,
    )
    if matched_scheme:
        sch_fin = compute_reconciled_financials(db, scheme_id=matched_scheme.id)
        context["scheme_detail"] = {
            "name": matched_scheme.name,
            "scheme_code": matched_scheme.scheme_code,
            "allocated": float(sch_fin.allocated),
            "sanctioned": float(sch_fin.sanctioned),
            "released": float(sch_fin.released),
            "recorded_expenditure": float(sch_fin.recorded_expenditure),
            "source_url": matched_scheme.source_url,
        }

    # Check contractor or project code mentions
    projects = list(db.scalars(select(Project).where(Project.deleted_at.is_(None))).all())
    matched_proj = next(
        (p for p in projects if p.project_code.lower() in q_lower or any(w in p.name.lower() for w in q_lower.split() if len(w) > 5)),
        None,
    )
    if matched_proj:
        pfin = compute_reconciled_financials(db, project_id=matched_proj.id)
        ctr_rows = db.execute(
            select(Contractor, ProjectContract)
            .join(ProjectContract, ProjectContract.contractor_id == Contractor.id)
            .where(ProjectContract.project_id == matched_proj.id)
        ).all()
        src = db.get(GovernmentSource, matched_proj.source_id) if matched_proj.source_id else None
        context["project_detail"] = {
            "project_code": matched_proj.project_code,
            "name": matched_proj.name,
            "status": matched_proj.status,
            "sanctioned": float(pfin.sanctioned),
            "released": float(pfin.released),
            "recorded_expenditure": float(pfin.recorded_expenditure),
            "unspent_released_balance": float(pfin.unspent_released_balance)
            if pfin.unspent_released_balance is not None
            else None,
            "official_physical_progress_pct": matched_proj.official_physical_progress_pct,
            "contractors": [
                {
                    "name": c.name,
                    "registration_number": c.registration_number,
                    "contract_amount": float(pc.contract_amount) if pc.contract_amount is not None else None,
                }
                for c, pc in ctr_rows
            ],
            "source_name": src.name if src else None,
            "source_url": matched_proj.source_url,
            "last_synced_at": matched_proj.last_synced_at.isoformat() if matched_proj.last_synced_at else None,
        }
        context["citations"].append(
            {
                "title": matched_proj.name,
                "source_name": src.name if src else "Official Source",
                "source_url": matched_proj.source_url,
                "record_type": "project",
                "record_id": str(matched_proj.id),
                "last_synced_at": matched_proj.last_synced_at.isoformat() if matched_proj.last_synced_at else None,
            }
        )

    # Check delayed/flagged projects or top-funded queries when asked
    if any(k in q_lower for k in ("delay", "delayed", "flag", "stalled", "anomal", "willamb", "विलंब", "देरी")):
        delayed = list(
            db.scalars(
                select(Project)
                .where(Project.deleted_at.is_(None), Project.status.in_(["delayed", "stalled", "flagged"]))
                .limit(8)
            ).all()
        )
        context["delayed_projects"] = [
            {
                "project_code": p.project_code,
                "name": p.name,
                "status": p.status,
                "physical_progress_pct": p.official_physical_progress_pct,
                "source_url": p.source_url,
            }
            for p in delayed
        ]

    # National summary + FY comparison
    national_fin = compute_reconciled_financials(db)
    analytics = get_national_analytics_bundle(db)
    top_districts = db.execute(
        select(District.name, func.count(Project.id))
        .join(Project, Project.district_id == District.id)
        .group_by(District.name)
        .order_by(func.count(Project.id).desc())
        .limit(5)
    ).all()

    context["national_overview"] = {
        "integrated_states_uts": [s.name for s in integrated_states],
        "integrated_states_count": len(integrated_states),
        "total_states_uts_count": len(all_states),
        "total_allocated": float(national_fin.allocated),
        "total_sanctioned": float(national_fin.sanctioned),
        "total_released": float(national_fin.released),
        "total_recorded_expenditure": float(national_fin.recorded_expenditure),
        "financial_year_comparison": analytics["financial_year_comparison"],
        "top_districts_by_project_count": [{"district": dn, "projects": int(cnt)} for dn, cnt in top_districts],
    }

    return context
