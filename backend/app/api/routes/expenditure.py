from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.expenditure_service import export_expenditures_csv, list_expenditures

router = APIRouter(prefix="/expenditure", tags=["Expenditure Tracker"])


@router.get("")
def get_expenditures(
    search: str | None = Query(default=None),
    state_id: UUID | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    scheme_id: UUID | None = Query(default=None),
    financial_year_id: UUID | None = Query(default=None),
    verification_status: str | None = Query(default=None),
    sort_by: str = Query(default="record_date", pattern="^(record_date|amount)$"),
    sort_dir: str = Query(default="desc", pattern="^(asc|desc)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return list_expenditures(
        db,
        search=search,
        state_id=state_id,
        department_id=department_id,
        scheme_id=scheme_id,
        financial_year_id=financial_year_id,
        verification_status=verification_status,
        sort_by=sort_by,
        sort_dir=sort_dir,
        page=page,
        page_size=page_size,
    )


@router.get("/export.csv")
def export_csv(
    search: str | None = Query(default=None),
    state_id: UUID | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    scheme_id: UUID | None = Query(default=None),
    financial_year_id: UUID | None = Query(default=None),
    db: Session = Depends(get_db),
):
    csv_body = export_expenditures_csv(
        db,
        search=search,
        state_id=state_id,
        department_id=department_id,
        scheme_id=scheme_id,
        financial_year_id=financial_year_id,
    )
    return Response(
        content=csv_body,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="jan_nidhi_expenditure.csv"'},
    )
