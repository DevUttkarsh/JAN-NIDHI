from uuid import UUID

from app.ai.document_service import chunk_and_store_document_text
from app.database.connection import SessionLocal
from app.models import Document
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.document_tasks.index_document_task")
def index_document_task(document_id: str) -> dict:
    """Index extracted document text chunks for RAG retrieval."""
    with SessionLocal() as db:
        doc = db.get(Document, UUID(document_id))
        if not doc:
            return {"status": "not_found"}
        chunks = chunk_and_store_document_text(db, doc)
        db.commit()
        return {"status": "indexed", "chunks": chunks}
