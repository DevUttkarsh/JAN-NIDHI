from datetime import UTC, date, datetime
from uuid import UUID

import boto3
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.document_service import chunk_and_store_document_text
from app.core.config import get_settings
from app.models import Department, Document, GovernmentSource, Project, Scheme, State


def list_documents(
    db: Session,
    *,
    document_type: str | None = None,
    state_id=None,
    search: str | None = None,
) -> list[dict]:
    stmt = (
        select(Document, Project.name, Scheme.name, Department.name, State.name, GovernmentSource.name)
        .join(Project, Document.project_id == Project.id, isouter=True)
        .join(Scheme, Document.scheme_id == Scheme.id, isouter=True)
        .join(Department, Document.department_id == Department.id, isouter=True)
        .join(State, Document.state_id == State.id, isouter=True)
        .join(GovernmentSource, Document.source_id == GovernmentSource.id, isouter=True)
        .where(Document.deleted_at.is_(None))
        .order_by(Document.published_date.desc().nullslast(), Document.created_at.desc())
    )
    if document_type:
        stmt = stmt.where(Document.document_type == document_type)
    if state_id:
        stmt = stmt.where(Document.state_id == state_id)
    if search:
        stmt = stmt.where((Document.title.ilike(f"%{search}%")) | (Document.extracted_text.ilike(f"%{search}%")))

    rows = db.execute(stmt).all()
    return [
        {
            "id": doc.id,
            "title": doc.title,
            "document_type": doc.document_type,
            "project_id": doc.project_id,
            "project_name": pname,
            "scheme_name": sname,
            "department_name": dname,
            "state_name": stname,
            "file_url": doc.file_url,
            "mime_type": doc.mime_type,
            "published_date": doc.published_date,
            "extracted_text": doc.extracted_text,
            "verification_status": doc.verification_status,
            "source_name": srcname,
            "source_url": doc.source_url,
        }
        for doc, pname, sname, dname, stname, srcname in rows
    ]


def upload_to_object_storage(file_bytes: bytes, object_key: str, content_type: str) -> str | None:
    """Upload document bytes to configured S3-compatible object storage and return public/object URL."""
    settings = get_settings()
    if not (settings.S3_ACCESS_KEY_ID and settings.S3_SECRET_ACCESS_KEY and settings.S3_BUCKET_NAME):
        return None
    client = boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT_URL or None,
        aws_access_key_id=settings.S3_ACCESS_KEY_ID,
        aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
        region_name=settings.S3_REGION,
    )
    client.put_object(
        Bucket=settings.S3_BUCKET_NAME,
        Key=object_key,
        Body=file_bytes,
        ContentType=content_type,
    )
    if settings.S3_ENDPOINT_URL:
        return f"{settings.S3_ENDPOINT_URL.rstrip('/')}/{settings.S3_BUCKET_NAME}/{object_key}"
    return f"https://{settings.S3_BUCKET_NAME}.s3.{settings.S3_REGION}.amazonaws.com/{object_key}"


def register_approved_document(
    db: Session,
    *,
    title: str,
    document_type: str,
    file_url: str,
    object_key: str | None = None,
    mime_type: str = "application/pdf",
    extracted_text: str | None = None,
    project_id: UUID | None = None,
    scheme_id: UUID | None = None,
    department_id: UUID | None = None,
    state_id: UUID | None = None,
    source_url: str | None = None,
) -> Document:
    """Persist an approved supporting document and index extracted text for RAG search."""
    now = datetime.now(UTC)
    doc = Document(
        title=title,
        document_type=document_type,
        project_id=project_id,
        scheme_id=scheme_id,
        department_id=department_id,
        state_id=state_id,
        file_url=file_url,
        object_key=object_key,
        mime_type=mime_type,
        published_date=date.today(),
        extracted_text=extracted_text,
        source_url=source_url or file_url,
        fetched_at=now,
        last_synced_at=now,
        verification_status="verified",
    )
    db.add(doc)
    db.flush()
    if extracted_text:
        chunk_and_store_document_text(db, doc)
    return doc
