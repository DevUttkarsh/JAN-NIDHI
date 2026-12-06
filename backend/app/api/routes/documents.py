from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models import Document, GovernmentSource, Project
from app.schemas.public import DocumentItemSchema
from app.services.document_service import list_documents

router = APIRouter(prefix="/documents", tags=["Documents & Reports"])


@router.get("", response_model=list[DocumentItemSchema])
def get_documents(
    document_type: str | None = Query(default=None),
    state_id: UUID | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return list_documents(db, document_type=document_type, state_id=state_id, search=search)


@router.get("/{document_id}")
def get_document_evidence(document_id: UUID, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc or doc.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Document not found")
    proj = db.get(Project, doc.project_id) if doc.project_id else None
    src = db.get(GovernmentSource, doc.source_id) if doc.source_id else None
    return {
        "id": str(doc.id),
        "title": doc.title,
        "document_type": doc.document_type,
        "project_code": proj.project_code if proj else None,
        "project_name": proj.name if proj else None,
        "file_url": doc.file_url,
        "source_url": doc.source_url,
        "source_name": src.name if src else None,
        "published_date": doc.published_date.isoformat() if doc.published_date else None,
        "extracted_text": doc.extracted_text,
        "verification_status": doc.verification_status,
        "last_synced_at": doc.last_synced_at.isoformat() if doc.last_synced_at else None,
    }
