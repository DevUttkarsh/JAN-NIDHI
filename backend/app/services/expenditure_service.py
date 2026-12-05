import csv
import io
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Department,
    Expenditure,
    FinancialYear,
    GovernmentSource,
    Project,
    Scheme,
    State,
)


def list_expenditures(
    db: Session,
    *,
    search: str | None = None,
    state_id: UUID | None = None,
    department_id: UUID | None = None,
    scheme_id: UUID | None = None,
    financial_year_id: UUID | None = None,
    verification_status: str | None = None,
    sort_by: str = "record_date",
    sort_dir: str = "desc",
    page: int = 1,
    page_size: int = 20,
) -> dict:
    stmt = (
        select(
            Expenditure,
            Project.name,
            Project.project_code,
            Department.name,
            Scheme.name,
            FinancialYear.label,
            GovernmentSource.name,
            State.name,
        )
        .join(Project, Expenditure.project_id == Project.id, isouter=True)
        .join(Department, Expenditure.department_id == Department.id, isouter=True)
        .join(Scheme, Expenditure.scheme_id == Scheme.id, isouter=True)
        .join(FinancialYear, Expenditure.financial_year_id == FinancialYear.id)
        .join(GovernmentSource, Expenditure.source_id == GovernmentSource.id, isouter=True)
        .join(State, Expenditure.state_id == State.id, isouter=True)
        .where(Expenditure.deleted_at.is_(None))
    )

    if state_id:
        stmt = stmt.where(Expenditure.state_id == state_id)
    if department_id:
        stmt = stmt.where(Expenditure.department_id == department_id)
    if scheme_id:
        stmt = stmt.where(Expenditure.scheme_id == scheme_id)
    if financial_year_id:
        stmt = stmt.where(Expenditure.financial_year_id == financial_year_id)
    if verification_status:
        stmt = stmt.where(Expenditure.verification_status == verification_status)
    if search:
        stmt = stmt.where(
            (Project.name.ilike(f"%{search}%"))
            | (Expenditure.expenditure_category.ilike(f"%{search}%"))
            | (Expenditure.voucher_number.ilike(f"%{search}%"))
            | (Department.name.ilike(f"%{search}%"))
        )

    order_col = Expenditure.amount if sort_by == "amount" else Expenditure.record_date
    stmt = stmt.order_by(order_col.asc() if sort_dir == "asc" else order_col.desc())

    rows = db.execute(stmt).all()
    total = len(rows)
    start = (max(page, 1) - 1) * page_size
    sliced = rows[start : start + page_size]

    items = [
        {
            "id": str(exp.id),
            "external_record_id": exp.external_record_id,
            "project_id": str(exp.project_id) if exp.project_id else None,
            "project_name": pname,
            "project_code": pcode,
            "department_name": dname,
            "scheme_name": sname,
            "state_name": stname,
            "amount": float(exp.amount),
            "expenditure_category": exp.expenditure_category,
            "financial_year": fyl,
            "record_date": exp.record_date.isoformat() if exp.record_date else None,
            "voucher_number": exp.voucher_number,
            "source_name": srcname,
            "source_url": exp.source_url,
            "verification_status": exp.verification_status,
        }
        for exp, pname, pcode, dname, sname, fyl, srcname, stname in sliced
    ]

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": max((total + page_size - 1) // page_size, 1),
    }


def export_expenditures_csv(db: Session, **filters) -> str:
    """Export filtered expenditure records to CSV with source provenance."""
    data = list_expenditures(db, page=1, page_size=5000, **filters)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "Record ID",
            "External Record ID",
            "Project",
            "Department",
            "Scheme",
            "State",
            "Amount (INR)",
            "Category",
            "Financial Year",
            "Record Date",
            "Source",
            "Source URL",
            "Verification Status",
        ]
    )
    for row in data["items"]:
        writer.writerow(
            [
                row["id"],
                row["external_record_id"] or "",
                row["project_name"] or "",
                row["department_name"] or "",
                row["scheme_name"] or "",
                row["state_name"] or "",
                row["amount"],
                row["expenditure_category"],
                row["financial_year"],
                row["record_date"] or "",
                row["source_name"] or "",
                row["source_url"] or "",
                row["verification_status"],
            ]
        )
    return buf.getvalue()
