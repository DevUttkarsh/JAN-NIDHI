import uuid
from datetime import date

from sqlalchemy import JSON, Date, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base
from app.models.mixins import (
    SoftDeleteMixin,
    SourceTraceabilityMixin,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
)


class Document(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, SourceTraceabilityMixin, Base):
    """Official supporting documents: sanction orders, utilization certificates, audit PDFs."""

    __tablename__ = "documents"

    title: Mapped[str] = mapped_column(String(280), nullable=False, index=True)
    document_type: Mapped[str] = mapped_column(
        String(64), nullable=False, index=True
    )  # sanction_order | utilization_certificate | progress_report | tender_notice | audit_report
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True
    )
    scheme_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True, index=True
    )
    department_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True, index=True
    )
    state_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("states.id", ondelete="SET NULL"), nullable=True, index=True
    )
    file_url: Mapped[str] = mapped_column(String(1024), nullable=False)
    object_key: Mapped[str | None] = mapped_column(String(512), nullable=True)
    mime_type: Mapped[str] = mapped_column(String(100), default="application/pdf", nullable=False)
    published_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    extracted_text: Mapped[str | None] = mapped_column(Text, nullable=True)


class DocumentEmbedding(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Chunked document embeddings supporting pgvector on PostgreSQL and JSON cosine search fallback."""

    __tablename__ = "document_embeddings"

    document_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)
    embedding_vector: Mapped[list[float] | None] = mapped_column(JSON, nullable=True)
    embedding_model: Mapped[str | None] = mapped_column(String(120), nullable=True)
