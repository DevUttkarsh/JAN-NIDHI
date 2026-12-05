from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.project_service import get_project_detail, list_projects

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("")
def get_projects(
    state_id: UUID | None = Query(default=None),
    district_id: UUID | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    scheme_id: UUID | None = Query(default=None),
    status: str | None = Query(default=None),
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return list_projects(
        db,
        state_id=state_id,
        district_id=district_id,
        department_id=department_id,
        scheme_id=scheme_id,
        status=status,
        search=search,
        page=page,
        page_size=page_size,
    )


@router.get("/{project_id_or_code}")
def get_single_project(project_id_or_code: str, db: Session = Depends(get_db)):
    detail = get_project_detail(db, project_id_or_code)
    if not detail:
        raise HTTPException(status_code=404, detail="Project not found")
    return detail
