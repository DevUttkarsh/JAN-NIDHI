from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.analytics.district_analytics import get_district_analytics
from app.database.connection import get_db
from app.models import District
from app.schemas.public import DistrictSummarySchema
from app.services.geography_service import list_districts

router = APIRouter(prefix="/districts", tags=["Districts"])


@router.get("", response_model=list[DistrictSummarySchema])
def get_districts(state_id: UUID | None = Query(default=None), db: Session = Depends(get_db)):
    return list_districts(db, state_id=state_id)


@router.get("/{district_id}")
def get_district_detail(district_id: UUID, db: Session = Depends(get_db)):
    dist = db.get(District, district_id)
    if not dist:
        raise HTTPException(status_code=404, detail="District not found")
    return get_district_analytics(db, dist)
