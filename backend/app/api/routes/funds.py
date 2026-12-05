from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.fund_service import get_fund_tracker_records

router = APIRouter(prefix="/funds", tags=["Fund Tracker"])


@router.get("")
def get_funds(
    state_id: UUID | None = Query(default=None),
    district_id: UUID | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    scheme_id: UUID | None = Query(default=None),
    project_id: UUID | None = Query(default=None),
    financial_year_id: UUID | None = Query(default=None),
    release_status: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return get_fund_tracker_records(
        db,
        state_id=state_id,
        district_id=district_id,
        department_id=department_id,
        scheme_id=scheme_id,
        project_id=project_id,
        financial_year_id=financial_year_id,
        release_status=release_status,
    )
