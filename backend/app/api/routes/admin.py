import re
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies import record_audit_log, require_permission
from app.core.config import get_settings
from app.core.permissions import PermissionCode
from app.core.security import validate_public_http_url
from app.database.connection import check_database_health, get_db
from app.models import (
    ApiConnector,
    AuditLog,
    DataQualityReport,
    Department,
    Document,
    Expenditure,
    Feedback,
    GovernmentLevel,
    GovernmentSource,
    PlatformSetting,
    Project,
    Scheme,
    State,
    SyncHistory,
    User,
    VerificationRecord,
)
from app.schemas.admin import (
    AdminDepartmentCreateRequest,
    AdminSchemeCreateRequest,
    ConnectorUpdateRequest,
    FeedbackModerationRequest,
    PlatformSettingUpdateRequest,
    SourceCreateRequest,
    VerificationCreateRequest,
)
from app.services.document_service import register_approved_document, upload_to_object_storage
from app.services.sync_service import (
    list_sync_history,
    sync_all_enabled_connectors,
    trigger_connector_sync,
)

router = APIRouter(prefix="/admin", tags=["Administrative Portal"])


@router.get("/overview")
def admin_dashboard_overview(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PermissionCode.REVIEW_RECORDS)),
):
    total_sources = int(db.scalar(select(func.count(GovernmentSource.id))) or 0)
    active_connectors = int(
        db.scalar(select(func.count(ApiConnector.id)).where(ApiConnector.is_enabled.is_(True))) or 0
    )
    failed_connectors = int(
        db.scalar(select(func.count(ApiConnector.id)).where(ApiConnector.last_run_status == "failed")) or 0
    )
    last_sync = db.scalar(select(func.max(SyncHistory.completed_at)))
    total_projects = int(db.scalar(select(func.count(Project.id)).where(Project.deleted_at.is_(None))) or 0)
    total_expenditures = int(
        db.scalar(select(func.count(Expenditure.id)).where(Expenditure.deleted_at.is_(None))) or 0
    )
    pending_review = int(
        db.scalar(
            select(func.count(Expenditure.id)).where(
                Expenditure.deleted_at.is_(None),
                Expenditure.verification_status.in_(["unverified", "under_review"]),
            )
        )
        or 0
    )
    quality_warnings = int(
        db.scalar(select(func.count(DataQualityReport.id)).where(DataQualityReport.status == "open")) or 0
    )
    api_errors = int(
        db.scalar(select(func.count(SyncHistory.id)).where(SyncHistory.status == "failed")) or 0
    )

    return {
        "total_integrated_sources": total_sources,
        "active_connectors": active_connectors,
        "failed_connectors": failed_connectors,
        "last_synchronization": last_sync.isoformat() if last_sync else None,
        "total_imported_records": total_projects + total_expenditures,
        "records_pending_review": pending_review,
        "data_quality_warnings": quality_warnings,
        "api_errors": api_errors,
        "database_health": check_database_health(),
        "background_job_status": "configured (Celery + Redis / Render Cron)",
    }


@router.post("/sources", status_code=status.HTTP_201_CREATED)
def create_source(
    payload: SourceCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.MANAGE_SOURCES)),
):
    if db.scalar(select(GovernmentSource).where(GovernmentSource.code == payload.code)):
        raise HTTPException(status_code=409, detail="Source code already exists")
    src = GovernmentSource(
        code=payload.code,
        name=payload.name,
        source_type=payload.source_type,
        base_url=payload.base_url,
        dataset_categories=payload.dataset_categories,
        integration_status=payload.integration_status,
        update_frequency=payload.update_frequency,
        coverage_limitations=payload.coverage_limitations,
    )
    db.add(src)
    db.flush()
    conn = ApiConnector(
        source_id=src.id,
        connector_key=payload.code.lower(),
        display_name=f"{payload.name} Connector",
        is_enabled=False,
    )
    db.add(conn)
    record_audit_log(
        db,
        actor=actor,
        action="create_government_source",
        resource_type="government_source",
        resource_id=str(src.id),
        after_state={"code": src.code, "name": src.name},
        request=request,
    )
    db.commit()
    return {"id": str(src.id), "code": src.code}


@router.get("/connectors")
def list_connectors(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PermissionCode.REVIEW_RECORDS)),
):
    rows = db.execute(
        select(ApiConnector, GovernmentSource.name, GovernmentSource.code, GovernmentSource.integration_status)
        .join(GovernmentSource, ApiConnector.source_id == GovernmentSource.id)
    ).all()
    return [
        {
            "id": str(c.id),
            "connector_key": c.connector_key,
            "display_name": c.display_name,
            "source_name": sname,
            "source_code": scode,
            "source_status": sstatus,
            "is_enabled": c.is_enabled,
            "schedule_cron": c.schedule_cron,
            "last_run_status": c.last_run_status,
            "last_run_at": c.last_run_at.isoformat() if c.last_run_at else None,
        }
        for c, sname, scode, sstatus in rows
    ]


@router.patch("/connectors/{connector_id}")
def update_connector(
    connector_id: UUID,
    payload: ConnectorUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.MANAGE_CONNECTORS)),
):
    conn = db.get(ApiConnector, connector_id)
    if not conn:
        raise HTTPException(status_code=404, detail="Connector not found")
    before = {"is_enabled": conn.is_enabled, "schedule_cron": conn.schedule_cron}
    if payload.is_enabled is not None:
        conn.is_enabled = payload.is_enabled
    if payload.schedule_cron is not None:
        conn.schedule_cron = payload.schedule_cron
    if payload.config_json is not None:
        conn.config_json = {**conn.config_json, **payload.config_json}
    record_audit_log(
        db,
        actor=actor,
        action="update_connector",
        resource_type="api_connector",
        resource_id=str(conn.id),
        before_state=before,
        after_state={"is_enabled": conn.is_enabled, "schedule_cron": conn.schedule_cron},
        request=request,
    )
    db.commit()
    return {"id": str(conn.id), "is_enabled": conn.is_enabled, "schedule_cron": conn.schedule_cron}


@router.post("/connectors/{connector_id}/sync")
async def trigger_sync(
    connector_id: UUID,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.RUN_SYNC)),
):
    try:
        res = await trigger_connector_sync(db, connector_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    record_audit_log(
        db,
        actor=actor,
        action="trigger_connector_sync",
        resource_type="api_connector",
        resource_id=str(connector_id),
        after_state=res,
        request=request,
    )
    db.commit()
    return res


@router.post("/sync-all")
async def trigger_sync_all(
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.RUN_SYNC)),
):
    summary = await sync_all_enabled_connectors(db)
    record_audit_log(
        db,
        actor=actor,
        action="trigger_sync_all",
        resource_type="api_connector",
        resource_id="all",
        after_state={"connector_count": len(summary.get("connectors", []))},
        request=request,
    )
    db.commit()
    return summary


@router.get("/sync-history")
def admin_sync_history(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PermissionCode.REVIEW_RECORDS)),
):
    return list_sync_history(db, limit=100)


@router.post("/verifications", status_code=status.HTTP_201_CREATED)
def create_verification_annotation(
    payload: VerificationCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.REVIEW_RECORDS)),
):
    """Add review/verification annotation without overwriting original source payload or amounts."""
    entity_models = {
        "project": Project,
        "expenditure": Expenditure,
        "document": Document,
    }
    prev_status = None
    model = entity_models.get(payload.entity_type)
    if model:
        target = db.get(model, payload.entity_id)
        if not target:
            raise HTTPException(status_code=404, detail=f"{payload.entity_type} not found")
        prev_status = target.verification_status
        target.verification_status = payload.new_status

    vr = VerificationRecord(
        entity_type=payload.entity_type,
        entity_id=payload.entity_id,
        reviewer_id=actor.id,
        previous_status=prev_status,
        new_status=payload.new_status,
        review_notes=payload.review_notes,
        discrepancy_flag=payload.discrepancy_flag,
    )
    db.add(vr)
    record_audit_log(
        db,
        actor=actor,
        action="verify_record",
        resource_type=payload.entity_type,
        resource_id=str(payload.entity_id),
        before_state={"verification_status": prev_status},
        after_state={"verification_status": payload.new_status, "discrepancy_flag": payload.discrepancy_flag},
        request=request,
    )
    db.commit()
    return {"id": str(vr.id), "new_status": vr.new_status}


@router.get("/verifications")
def list_verifications(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PermissionCode.REVIEW_RECORDS)),
):
    items = list(db.scalars(select(VerificationRecord).order_by(VerificationRecord.created_at.desc()).limit(100)).all())
    return [
        {
            "id": str(v.id),
            "entity_type": v.entity_type,
            "entity_id": str(v.entity_id),
            "previous_status": v.previous_status,
            "new_status": v.new_status,
            "review_notes": v.review_notes,
            "discrepancy_flag": v.discrepancy_flag,
            "created_at": v.created_at.isoformat(),
        }
        for v in items
    ]


@router.get("/quality-reports")
def list_quality_reports(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PermissionCode.VIEW_QUALITY_REPORTS)),
):
    items = list(db.scalars(select(DataQualityReport).order_by(DataQualityReport.created_at.desc())).all())
    return [
        {
            "id": str(q.id),
            "severity": q.severity,
            "category": q.category,
            "entity_type": q.entity_type,
            "summary": q.summary,
            "status": q.status,
            "created_at": q.created_at.isoformat(),
        }
        for q in items
    ]


@router.get("/feedback")
def list_all_feedback(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PermissionCode.REVIEW_RECORDS)),
):
    items = list(db.scalars(select(Feedback).order_by(Feedback.created_at.desc())).all())
    proj_ids = {f.project_id for f in items if f.project_id}
    projs_by_id = (
        {p.id: p for p in db.scalars(select(Project).where(Project.id.in_(proj_ids))).all()}
        if proj_ids
        else {}
    )
    return [
        {
            "id": str(f.id),
            "citizen_name": f.citizen_name,
            "citizen_email": f.citizen_email,
            "category": f.category,
            "project_id": str(f.project_id) if f.project_id else None,
            "project_code": projs_by_id[f.project_id].project_code if f.project_id in projs_by_id else None,
            "project_name": projs_by_id[f.project_id].name if f.project_id in projs_by_id else None,
            "subject": f.subject,
            "message": f.message,
            "status": f.status,
            "admin_response": f.admin_response,
            "created_at": f.created_at.isoformat(),
        }
        for f in items
    ]


@router.patch("/feedback/{feedback_id}")
def moderate_feedback(
    feedback_id: UUID,
    payload: FeedbackModerationRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.MODERATE_FEEDBACK)),
):
    fb = db.get(Feedback, feedback_id)
    if not fb:
        raise HTTPException(status_code=404, detail="Feedback not found")
    before = {"status": fb.status}
    fb.status = payload.status
    if payload.admin_response is not None:
        fb.admin_response = payload.admin_response
    record_audit_log(
        db,
        actor=actor,
        action="moderate_feedback",
        resource_type="feedback",
        resource_id=str(fb.id),
        before_state=before,
        after_state={"status": fb.status},
        request=request,
    )
    db.commit()
    return {"id": str(fb.id), "status": fb.status, "admin_response": fb.admin_response}


@router.get("/audit-logs")
def get_audit_logs(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PermissionCode.VIEW_AUDIT_LOGS)),
):
    logs = list(db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(100)).all())
    return [
        {
            "id": str(a.id),
            "actor_email": a.actor_email,
            "action": a.action,
            "resource_type": a.resource_type,
            "resource_id": a.resource_id,
            "before_state": a.before_state,
            "after_state": a.after_state,
            "ip_address": a.ip_address,
            "created_at": a.created_at.isoformat(),
        }
        for a in logs
    ]


@router.get("/settings")
def get_platform_settings(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PermissionCode.REVIEW_RECORDS)),
):
    items = list(db.scalars(select(PlatformSetting).order_by(PlatformSetting.key)).all())
    return [{"key": s.key, "value_json": s.value_json, "description": s.description} for s in items]


@router.put("/settings/{key}")
def update_platform_setting(
    key: str,
    payload: PlatformSettingUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.MANAGE_SYSTEM_CONFIG)),
):
    setting = db.scalar(select(PlatformSetting).where(PlatformSetting.key == key))
    before = setting.value_json if setting else None
    if not setting:
        setting = PlatformSetting(key=key, value_json=payload.value_json, description=payload.description)
        db.add(setting)
    else:
        setting.value_json = payload.value_json
        if payload.description is not None:
            setting.description = payload.description
    record_audit_log(
        db,
        actor=actor,
        action="update_platform_setting",
        resource_type="platform_setting",
        resource_id=key,
        before_state=before,
        after_state=payload.value_json,
        request=request,
    )
    db.commit()
    return {"key": key, "value_json": setting.value_json}


@router.post("/departments", status_code=status.HTTP_201_CREATED)
def admin_create_department(
    payload: AdminDepartmentCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.MANAGE_RECORDS)),
):
    lvl = db.scalar(select(GovernmentLevel).where(GovernmentLevel.code == payload.government_level_code))
    if not lvl:
        raise HTTPException(status_code=400, detail="Invalid government_level_code")
    state = db.scalar(select(State).where(State.code == payload.state_code)) if payload.state_code else None
    dept = Department(
        name=payload.name,
        code=payload.code,
        government_level_id=lvl.id,
        state_id=state.id if state else None,
        description=payload.description,
        fetched_at=datetime.now(UTC),
        verification_status="verified",
    )
    db.add(dept)
    db.flush()
    record_audit_log(
        db,
        actor=actor,
        action="create_department",
        resource_type="department",
        resource_id=str(dept.id),
        after_state={"name": dept.name},
        request=request,
    )
    db.commit()
    return {"id": str(dept.id), "name": dept.name}


@router.post("/schemes", status_code=status.HTTP_201_CREATED)
def admin_create_scheme(
    payload: AdminSchemeCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.MANAGE_RECORDS)),
):
    lvl = db.scalar(select(GovernmentLevel).where(GovernmentLevel.code == payload.government_level_code))
    if not lvl:
        raise HTTPException(status_code=400, detail="Invalid government_level_code")
    state = db.scalar(select(State).where(State.code == payload.state_code)) if payload.state_code else None
    sch = Scheme(
        name=payload.name,
        scheme_code=payload.scheme_code,
        department_id=payload.department_id,
        government_level_id=lvl.id,
        state_id=state.id if state else None,
        geographical_coverage=payload.geographical_coverage,
        description=payload.description,
        financial_year_label=payload.financial_year_label,
        fetched_at=datetime.now(UTC),
        verification_status="verified",
    )
    db.add(sch)
    db.flush()
    record_audit_log(
        db,
        actor=actor,
        action="create_scheme",
        resource_type="scheme",
        resource_id=str(sch.id),
        after_state={"name": sch.name},
        request=request,
    )
    db.commit()
    return {"id": str(sch.id), "name": sch.name}


_ALLOWED_UPLOAD_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".txt", ".csv"}
_EXECUTABLE_MAGIC = (b"MZ", b"\x7fELF", b"#!")


def _validate_uploaded_document(filename: str | None, raw_bytes: bytes, content_type: str | None) -> tuple[str, str]:
    settings = get_settings()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(raw_bytes) > settings.MAX_UPLOAD_FILE_BYTES:
        raise HTTPException(status_code=413, detail="Uploaded file exceeds maximum 5 MB size limit.")

    base_name = Path(filename or "document.pdf").name
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", base_name).lstrip(".") or "document.pdf"
    ext = Path(safe_name).suffix.lower()
    if ext not in _ALLOWED_UPLOAD_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file extension. Allowed: PDF, PNG, JPG, TXT, CSV.")

    if raw_bytes.startswith(_EXECUTABLE_MAGIC):
        raise HTTPException(status_code=400, detail="Executable files are strictly prohibited.")

    if ext == ".pdf":
        if not raw_bytes.startswith(b"%PDF-"):
            raise HTTPException(status_code=400, detail="Invalid PDF file header.")
        return safe_name, "application/pdf"
    if ext == ".png":
        if not raw_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
            raise HTTPException(status_code=400, detail="Invalid PNG image header.")
        return safe_name, "image/png"
    if ext in {".jpg", ".jpeg"}:
        if not raw_bytes.startswith(b"\xff\xd8\xff"):
            raise HTTPException(status_code=400, detail="Invalid JPEG image header.")
        return safe_name, "image/jpeg"

    # TXT / CSV: ensure valid UTF-8 and reject embedded HTML/script payloads
    try:
        decoded_text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="Text/CSV uploads must be valid UTF-8.") from exc
    if "<script" in decoded_text.lower() or "<svg" in decoded_text.lower():
        raise HTTPException(status_code=400, detail="Active HTML/script content is not allowed in text uploads.")
    return safe_name, ("text/csv" if ext == ".csv" else "text/plain")


@router.post("/documents", status_code=status.HTTP_201_CREATED)
async def admin_upload_document(
    request: Request,
    title: str = Form(...),
    document_type: str = Form(default="progress_report"),
    source_url: str | None = Form(default=None),
    extracted_text: str | None = Form(default=None),
    project_id: UUID | None = Form(default=None),
    file: UploadFile | None = File(default=None),
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.UPLOAD_DOCUMENTS)),
):
    validated_source_url: str | None = None
    if source_url and source_url.strip():
        try:
            validated_source_url = validate_public_http_url(source_url)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    object_key = None
    file_url = validated_source_url or ""
    mime_type = "application/pdf"
    if file is not None:
        raw_bytes = await file.read()
        safe_name, mime_type = _validate_uploaded_document(file.filename, raw_bytes, file.content_type)
        object_key = f"documents/{uuid4()}-{safe_name}"
        uploaded_url = upload_to_object_storage(raw_bytes, object_key, mime_type)
        if uploaded_url:
            file_url = uploaded_url
        elif not file_url:
            file_url = f"https://storage.jannidhi.org/{object_key}"

    if not file_url:
        raise HTTPException(status_code=400, detail="Provide either source_url or an uploaded file")

    doc = register_approved_document(
        db,
        title=title,
        document_type=document_type,
        file_url=file_url,
        object_key=object_key,
        mime_type=mime_type,
        extracted_text=extracted_text,
        project_id=project_id,
        source_url=validated_source_url or file_url,
    )
    record_audit_log(
        db,
        actor=actor,
        action="upload_document",
        resource_type="document",
        resource_id=str(doc.id),
        after_state={"title": doc.title, "document_type": doc.document_type, "object_key": object_key},
        request=request,
    )
    db.commit()
    return {"id": str(doc.id), "title": doc.title, "file_url": doc.file_url}
