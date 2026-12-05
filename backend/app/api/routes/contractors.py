from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models import Contractor, Department, GovernmentSource, Project, ProjectContract, State

router = APIRouter(prefix="/contractors", tags=["Contractors"])


@router.get("")
def list_contractors(search: str | None = Query(default=None), db: Session = Depends(get_db)):
    stmt = (
        select(Contractor, State.name, GovernmentSource.name)
        .join(State, Contractor.state_id == State.id, isouter=True)
        .join(GovernmentSource, Contractor.source_id == GovernmentSource.id, isouter=True)
        .where(Contractor.deleted_at.is_(None))
        .order_by(Contractor.name)
    )
    if search:
        stmt = stmt.where(
            (Contractor.name.ilike(f"%{search}%")) | (Contractor.registration_number.ilike(f"%{search}%"))
        )

    rows = db.execute(stmt).all()
    out = []
    for ctr, st_name, src_name in rows:
        contracts = db.execute(
            select(ProjectContract, Project.name, Project.project_code, Department.name)
            .join(Project, ProjectContract.project_id == Project.id)
            .join(Department, ProjectContract.department_id == Department.id, isouter=True)
            .where(ProjectContract.contractor_id == ctr.id)
        ).all()

        out.append(
            {
                "id": str(ctr.id),
                "name": ctr.name,
                "registration_number": ctr.registration_number,
                "registration_authority": ctr.registration_authority,
                "entity_type": ctr.entity_type,
                "state_name": st_name,
                "source_name": src_name,
                "source_url": ctr.source_url,
                "contracts": [
                    {
                        "project_id": str(pc.project_id),
                        "project_name": pname,
                        "project_code": pcode,
                        "department_name": dname,
                        "contract_reference": pc.contract_reference,
                        "contract_amount": float(pc.contract_amount) if pc.contract_amount is not None else None,
                        "award_date": pc.award_date.isoformat() if pc.award_date else None,
                    }
                    for pc, pname, pcode, dname in contracts
                ],
            }
        )
    return out
