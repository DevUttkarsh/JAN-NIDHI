from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models import Feedback
from app.schemas.public import FeedbackCreateRequest

router = APIRouter(prefix="/feedback", tags=["Citizen Feedback"])


@router.post("", status_code=status.HTTP_201_CREATED)
def submit_feedback(payload: FeedbackCreateRequest, db: Session = Depends(get_db)):
    fb = Feedback(
        citizen_name=payload.citizen_name,
        citizen_email=str(payload.citizen_email) if payload.citizen_email else None,
        category=payload.category,
        state_id=payload.state_id,
        project_id=payload.project_id,
        subject=payload.subject,
        message=payload.message,
        status="submitted",
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return {
        "id": str(fb.id),
        "status": fb.status,
        "subject": fb.subject,
        "created_at": fb.created_at.isoformat(),
    }


@router.get("/public-summary")
def get_public_feedback_summary(db: Session = Depends(get_db)):
    items = list(db.scalars(select(Feedback).order_by(Feedback.created_at.desc()).limit(15)).all())
    return [
        {
            "id": str(f.id),
            "category": f.category,
            "subject": f.subject,
            "status": f.status,
            "admin_response": f.admin_response,
            "created_at": f.created_at.isoformat(),
        }
        for f in items
    ]
