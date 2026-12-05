from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.public import DashboardOverviewSchema
from app.services.dashboard_service import get_national_dashboard

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/overview", response_model=DashboardOverviewSchema)
def national_dashboard_overview(
    financial_year: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return get_national_dashboard(db, financial_year_label=financial_year)
