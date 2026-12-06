import math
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
    Document,
    FinancialYear,
    GeographicalLocation,
    LocalBody,
    Project,
    Scheme,
    State,
)
from app.schemas.public import ProjectMapMarkerSchema

router = APIRouter(prefix="/geography", tags=["Geography & India Map"])


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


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
    category: str | None = Query(default=None),
    min_lat: float | None = Query(default=None),
    max_lat: float | None = Query(default=None),
    min_lon: float | None = Query(default=None),
    max_lon: float | None = Query(default=None),
    center_lat: float | None = Query(default=None),
    center_lon: float | None = Query(default=None),
    radius_km: float | None = Query(default=None, ge=1, le=2000),
    db: Session = Depends(get_db),
):
    """Return ONLY projects with valid verified coordinates, supporting heatmap & area selection filters."""
    stmt = (
        select(Project, GeographicalLocation, Department.name, Scheme.name, State.name, District.name)
        .join(GeographicalLocation, Project.location_id == GeographicalLocation.id)
        .join(Department, Project.department_id == Department.id)
        .join(Scheme, Project.scheme_id == Scheme.id, isouter=True)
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
    if category:
        stmt = stmt.where(Project.category == category)
    if min_lat is not None and max_lat is not None and min_lon is not None and max_lon is not None:
        stmt = stmt.where(
            GeographicalLocation.latitude >= min_lat,
            GeographicalLocation.latitude <= max_lat,
            GeographicalLocation.longitude >= min_lon,
            GeographicalLocation.longitude <= max_lon,
        )

    rows = db.execute(stmt).all()
    markers: list[ProjectMapMarkerSchema] = []
    for proj, loc, dept_name, scheme_name, st_name, dist_name in rows:
        if center_lat is not None and center_lon is not None and radius_km is not None:
            if _haversine_km(center_lat, center_lon, loc.latitude, loc.longitude) > radius_km:
                continue

        fin = compute_reconciled_financials(db, project_id=proj.id)
        docs = list(
            db.scalars(select(Document).where(Document.project_id == proj.id, Document.deleted_at.is_(None))).all()
        )
        primary_doc = docs[0] if docs else None
        markers.append(
            ProjectMapMarkerSchema(
                id=proj.id,
                project_code=proj.project_code,
                name=proj.name,
                category=proj.category,
                status=proj.status,
                department_name=dept_name,
                scheme_name=scheme_name,
                state_name=st_name,
                district_name=dist_name,
                latitude=loc.latitude,
                longitude=loc.longitude,
                coordinate_source=loc.coordinate_source,
                sanctioned=fin.sanctioned,
                released=fin.released,
                recorded_expenditure=fin.recorded_expenditure,
                official_physical_progress_pct=proj.official_physical_progress_pct,
                evidence_count=len(docs),
                primary_evidence_title=primary_doc.title if primary_doc else None,
                primary_evidence_excerpt=primary_doc.extracted_text if primary_doc else None,
                source_url=proj.source_url,
                last_synced_at=proj.last_synced_at,
            )
        )
    return markers
