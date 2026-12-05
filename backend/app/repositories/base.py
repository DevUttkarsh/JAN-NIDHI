from typing import Generic, TypeVar
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

ModelT = TypeVar("ModelT")


class BaseRepository(Generic[ModelT]):
    """Generic SQLAlchemy repository with pagination helpers."""

    def __init__(self, db: Session, model: type[ModelT]):
        self.db = db
        self.model = model

    def get(self, entity_id: UUID) -> ModelT | None:
        return self.db.get(self.model, entity_id)

    def count(self) -> int:
        stmt = select(func.count()).select_from(self.model)
        return int(self.db.scalar(stmt) or 0)

    def list_paginated(self, page: int = 1, page_size: int = 20) -> tuple[list[ModelT], int]:
        offset = (max(page, 1) - 1) * page_size
        total = self.count()
        items = list(self.db.scalars(select(self.model).offset(offset).limit(page_size)).all())
        return items, total
