from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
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
