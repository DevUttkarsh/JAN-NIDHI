from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ai.embeddings import cosine_similarity, generate_embedding, tokenize
from app.models import Document, DocumentEmbedding, GovernmentSource


async def retrieve_relevant_documents(db: Session, query: str, top_k: int = 4) -> list[dict]:
    """Retrieve supporting document chunks via vector similarity + keyword hybrid scoring."""
    query_vec = await generate_embedding(query)
    q_tokens = tokenize(query)

    rows = db.execute(
        select(DocumentEmbedding, Document, GovernmentSource.name)
        .join(Document, DocumentEmbedding.document_id == Document.id)
        .join(GovernmentSource, Document.source_id == GovernmentSource.id, isouter=True)
        .where(Document.deleted_at.is_(None))
    ).all()

    scored: list[tuple[float, dict]] = []
    for emb, doc, src_name in rows:
        chunk_tokens = tokenize(f"{doc.title} {emb.chunk_text}")
        overlap = len(q_tokens & chunk_tokens) / max(len(q_tokens), 1)
        vec_score = cosine_similarity(query_vec, emb.embedding_vector) if (query_vec and emb.embedding_vector) else 0.0
        score = (0.65 * vec_score + 0.35 * overlap) if query_vec else overlap
        if score > 0 or not q_tokens:
            scored.append(
                (
                    score,
                    {
                        "document_id": str(doc.id),
                        "title": doc.title,
                        "document_type": doc.document_type,
                        "excerpt": emb.chunk_text,
                        "source_name": src_name,
                        "source_url": doc.source_url or doc.file_url,
                        "last_synced_at": doc.last_synced_at.isoformat() if doc.last_synced_at else None,
                    },
                )
            )

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in scored[:top_k]]
