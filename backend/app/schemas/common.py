from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class ORMBaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class SourceTraceSchema(BaseModel):
    source_name: str | None = None
    source_url: str | None = None
    external_record_id: str | None = None
    last_synced_at: datetime | None = None
    verification_status: str = "unverified"
