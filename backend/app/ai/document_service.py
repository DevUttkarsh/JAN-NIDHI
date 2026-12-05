from sqlalchemy.orm import Session

from app.models import Document, DocumentEmbedding


def chunk_and_store_document_text(db: Session, document: Document, chunk_size: int = 800) -> int:
    """Split extracted document text into chunks for RAG retrieval."""
    if not document.extracted_text:
        return 0
    text = document.extracted_text.strip()
    chunks = [text[i : i + chunk_size] for i in range(0, len(text), chunk_size)]
    for idx, chunk in enumerate(chunks):
        db.add(
            DocumentEmbedding(
                document_id=document.id,
                chunk_index=idx,
                chunk_text=chunk,
                embedding_vector=None,
                embedding_model="keyword-hybrid",
            )
        )
    db.flush()
    return len(chunks)
