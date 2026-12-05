from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.public import StateSummarySchema
from app.services.geography_service import get_state_detail, list_states_with_summary

router = APIRouter(prefix="/states", tags=["States & Union Territories"])


@router.get("", response_model=list[StateSummarySchema])
def get_all_states(
    entity_type: str | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return list_states_with_summary(db, entity_type=entity_type, search=search)


@router.get("/{slug_or_code}")
def get_single_state(slug_or_code: str, db: Session = Depends(get_db)):
    detail = get_state_detail(db, slug_or_code)
    if not detail:
        raise HTTPException(status_code=404, detail="State or Union Territory not found")
    return detail
