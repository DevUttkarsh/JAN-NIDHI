from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analytics.utilization import compute_reconciled_financials
from app.database.connection import get_db
from app.models import (
    Block,
    Department,
    District,
    FinancialYear,
    GeographicalLocation,
    LocalBody,
    Project,
    State,
)
from app.schemas.public import ProjectMapMarkerSchema

router = APIRouter(prefix="/geography", tags=["Geography & India Map"])


@router.get("/hierarchy")
def get_geography_hierarchy(db: Session = Depends(get_db)):
    states_count = len(list(db.scalars(select(State)).all()))
    districts_count = len(list(db.scalars(select(District)).all()))
    blocks_count = len(list(db.scalars(select(Block)).all()))
    local_bodies_count = len(list(db.scalars(select(LocalBody)).all()))
    fys = list(db.scalars(select(FinancialYear).order_by(FinancialYear.start_date)).all())
    return {
        "levels": ["India", "State/UT", "District", "Block/City", "Municipality/Panchayat", "Department", "Scheme", "Project"],
        "counts": {
            "states_and_uts": states_count,
            "districts": districts_count,
            "blocks": blocks_count,
            "local_bodies": local_bodies_count,
        },
        "financial_years": [{"id": str(fy.id), "label": fy.label, "is_current": fy.is_current} for fy in fys],
    }


@router.get("/map-markers", response_model=list[ProjectMapMarkerSchema])
def get_india_map_markers(
    state_id: UUID | None = Query(default=None),
    department_id: UUID | None = Query(default=None),
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """Return ONLY projects with valid verified coordinates (never invented coordinates)."""
    stmt = (
        select(Project, GeographicalLocation, Department.name, State.name, District.name)
        .join(GeographicalLocation, Project.location_id == GeographicalLocation.id)
        .join(Department, Project.department_id == Department.id)
        .join(State, Project.state_id == State.id)
        .join(District, Project.district_id == District.id, isouter=True)
        .where(
            Project.deleted_at.is_(None),
            GeographicalLocation.latitude.is_not(None),
            GeographicalLocation.longitude.is_not(None),
        )
    )
    if state_id:
        stmt = stmt.where(Project.state_id == state_id)
    if department_id:
        stmt = stmt.where(Project.department_id == department_id)
    if status:
        stmt = stmt.where(Project.status == status)

    rows = db.execute(stmt).all()
    markers: list[ProjectMapMarkerSchema] = []
    for proj, loc, dept_name, st_name, dist_name in rows:
        fin = compute_reconciled_financials(db, project_id=proj.id)
        markers.append(
            ProjectMapMarkerSchema(
                id=proj.id,
                project_code=proj.project_code,
                name=proj.name,
                status=proj.status,
                department_name=dept_name,
                state_name=st_name,
                district_name=dist_name,
                latitude=loc.latitude,
                longitude=loc.longitude,
                coordinate_source=loc.coordinate_source,
                released=fin.released,
                recorded_expenditure=fin.recorded_expenditure,
                official_physical_progress_pct=proj.official_physical_progress_pct,
                last_synced_at=proj.last_synced_at,
            )
        )
    return markers
