from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analytics.utilization import compute_reconciled_financials
from app.models import (
    Block,
    Contractor,
    Department,
    District,
    Document,
    GeographicalLocation,
    GovernmentLevel,
    GovernmentSource,
    LocalBody,
    Project,
    ProjectContract,
    ProjectMilestone,
    ProjectProgress,
    RawApiRecord,
    Scheme,
    State,
    VerificationRecord,
)


def list_projects(
    db: Session,
    *,
    state_id: UUID | None = None,
    district_id: UUID | None = None,
    department_id: UUID | None = None,
    scheme_id: UUID | None = None,
    status: str | None = None,
    search: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> dict:
    stmt = (
        select(Project, State.name, District.name, Department.name, Scheme.name, GovernmentSource.name)
        .join(State, Project.state_id == State.id, isouter=True)
        .join(District, Project.district_id == District.id, isouter=True)
        .join(Department, Project.department_id == Department.id, isouter=True)
        .join(Scheme, Project.scheme_id == Scheme.id, isouter=True)
        .join(GovernmentSource, Project.source_id == GovernmentSource.id, isouter=True)
        .where(Project.deleted_at.is_(None))
    )
    if state_id:
        stmt = stmt.where(Project.state_id == state_id)
    if district_id:
        stmt = stmt.where(Project.district_id == district_id)
    if department_id:
        stmt = stmt.where(Project.department_id == department_id)
    if scheme_id:
        stmt = stmt.where(Project.scheme_id == scheme_id)
    if status:
        stmt = stmt.where(Project.status == status)
    if search:
        stmt = stmt.where((Project.name.ilike(f"%{search}%")) | (Project.project_code.ilike(f"%{search}%")))

    rows = db.execute(stmt.order_by(Project.updated_at.desc())).all()
    total = len(rows)
    start = (max(page, 1) - 1) * page_size
    page_rows = rows[start : start + page_size]

    items = []
    for proj, st_name, dist_name, dept_name, sch_name, src_name in page_rows:
        fin = compute_reconciled_financials(db, project_id=proj.id)
        items.append(
            {
                "id": str(proj.id),
                "project_code": proj.project_code,
                "name": proj.name,
                "status": proj.status,
                "state_name": st_name,
                "district_name": dist_name,
                "department_name": dept_name,
                "scheme_name": sch_name,
                "source_name": src_name,
                "sanctioned": float(fin.sanctioned),
                "released": float(fin.released),
                "recorded_expenditure": float(fin.recorded_expenditure),
                "unspent_released_balance": float(fin.unspent_released_balance)
                if fin.unspent_released_balance is not None
                else None,
                "financial_utilization_pct": fin.financial_utilization_pct,
                "official_physical_progress_pct": proj.official_physical_progress_pct,
                "last_synced_at": proj.last_synced_at.isoformat() if proj.last_synced_at else None,
            }
        )

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max((total + page_size - 1) // page_size, 1),
    }


def get_project_detail(db: Session, project_id_or_code: str) -> dict | None:
    proj = None
    try:
        uid = UUID(project_id_or_code)
        proj = db.scalar(select(Project).where(Project.id == uid, Project.deleted_at.is_(None)))
    except ValueError:
        proj = db.scalar(select(Project).where(Project.project_code == project_id_or_code, Project.deleted_at.is_(None)))

    if not proj:
        return None

    fin = compute_reconciled_financials(db, project_id=proj.id)
    state = db.get(State, proj.state_id) if proj.state_id else None
    district = db.get(District, proj.district_id) if proj.district_id else None
    block = db.get(Block, proj.block_id) if proj.block_id else None
    local_body = db.get(LocalBody, proj.local_body_id) if proj.local_body_id else None
    loc = db.get(GeographicalLocation, proj.location_id) if proj.location_id else None
    dept = db.get(Department, proj.department_id)
    scheme = db.get(Scheme, proj.scheme_id) if proj.scheme_id else None
    gov_level = db.get(GovernmentLevel, proj.government_level_id)
    source = db.get(GovernmentSource, proj.source_id) if proj.source_id else None
    raw_record = db.get(RawApiRecord, proj.raw_record_id) if proj.raw_record_id else None

    contract_rows = db.execute(
        select(ProjectContract, Contractor)
        .join(Contractor, ProjectContract.contractor_id == Contractor.id)
        .where(ProjectContract.project_id == proj.id)
    ).all()
    contractors = [
        {
            "id": str(c.id),
            "name": c.name,
            "registration_number": c.registration_number,
            "registration_authority": c.registration_authority,
            "contract_reference": pc.contract_reference,
            "contract_amount": float(pc.contract_amount) if pc.contract_amount is not None else None,
            "award_date": pc.award_date.isoformat() if pc.award_date else None,
        }
        for pc, c in contract_rows
    ]

    milestones = list(
        db.scalars(select(ProjectMilestone).where(ProjectMilestone.project_id == proj.id)).all()
    )
    progress_logs = list(
        db.scalars(
            select(ProjectProgress).where(ProjectProgress.project_id == proj.id).order_by(ProjectProgress.reported_date.desc())
        ).all()
    )
    documents = list(
        db.scalars(select(Document).where(Document.project_id == proj.id, Document.deleted_at.is_(None))).all()
    )
    verifications = list(
        db.scalars(
            select(VerificationRecord)
            .where(VerificationRecord.entity_type == "project", VerificationRecord.entity_id == proj.id)
            .order_by(VerificationRecord.created_at.desc())
        ).all()
    )

    return {
        "id": str(proj.id),
        "project_code": proj.project_code,
        "name": proj.name,
        "category": proj.category,
        "description": proj.description,
        "status": proj.status,
        "government_level": gov_level.name if gov_level else None,
        "department": {"id": str(dept.id), "name": dept.name, "code": dept.code} if dept else None,
        "scheme": {"id": str(scheme.id), "name": scheme.name, "scheme_code": scheme.scheme_code} if scheme else None,
        "geography": {
            "state": state.name if state else None,
            "state_slug": state.slug if state else None,
            "district": district.name if district else None,
            "block": block.name if block else None,
            "local_body": local_body.name if local_body else None,
            "local_body_type": local_body.body_type if local_body else None,
            "latitude": loc.latitude if loc else None,
            "longitude": loc.longitude if loc else None,
            "coordinate_source": loc.coordinate_source if loc else None,
        },
        "dates": {
            "start_date": proj.start_date.isoformat() if proj.start_date else None,
            "expected_completion_date": proj.expected_completion_date.isoformat() if proj.expected_completion_date else None,
            "actual_completion_date": proj.actual_completion_date.isoformat() if proj.actual_completion_date else None,
        },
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
        "physical_progress": {
            "official_physical_progress_pct": proj.official_physical_progress_pct,
            "reported_at": proj.physical_progress_reported_at.isoformat() if proj.physical_progress_reported_at else None,
            "separation_notice": "Physical completion is tracked independently from financial expenditure.",
        },
        "contractors": contractors,
        "milestones": [
            {
                "id": str(m.id),
                "title": m.title,
                "status": m.status,
                "weight_pct": m.weight_pct,
                "target_date": m.target_date.isoformat() if m.target_date else None,
                "completed_date": m.completed_date.isoformat() if m.completed_date else None,
            }
            for m in milestones
        ],
        "progress_history": [
            {
                "id": str(pl.id),
                "reported_date": pl.reported_date.isoformat(),
                "physical_progress_pct": pl.physical_progress_pct,
                "stage_summary": pl.stage_summary,
                "reporting_agency": pl.reporting_agency,
            }
            for pl in progress_logs
        ],
        "documents": [
            {
                "id": str(d.id),
                "title": d.title,
                "document_type": d.document_type,
                "file_url": d.file_url,
                "published_date": d.published_date.isoformat() if d.published_date else None,
                "extracted_text": d.extracted_text,
                "source_url": d.source_url,
                "verification_status": d.verification_status,
            }
            for d in documents
        ],
        "source_provenance": {
            "source_name": source.name if source else None,
            "source_code": source.code if source else None,
            "source_url": proj.source_url,
            "external_record_id": proj.external_record_id,
            "fetched_at": proj.fetched_at.isoformat() if proj.fetched_at else None,
            "last_synced_at": proj.last_synced_at.isoformat() if proj.last_synced_at else None,
            "verification_status": proj.verification_status,
            "raw_record_payload": raw_record.raw_payload if raw_record else None,
        },
        "review_annotations": [
            {
                "new_status": v.new_status,
                "review_notes": v.review_notes,
                "discrepancy_flag": v.discrepancy_flag,
                "created_at": v.created_at.isoformat(),
            }
            for v in verifications
        ],
    }
