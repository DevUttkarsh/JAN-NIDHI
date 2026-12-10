from fastapi import APIRouter, Depends, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.config import get_settings
from app.database.connection import get_db
from app.models import Feedback, User
from app.schemas.public import FeedbackCreateRequest
from app.services.email_service import send_email
from app.services.email_templates import render_feedback_confirmation_email
from app.services.rate_limiter import enforce_ip_rate_limit

router = APIRouter(prefix="/feedback", tags=["Citizen Feedback"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    payload: FeedbackCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if get_settings().ENVIRONMENT != "test":
        enforce_ip_rate_limit(db, request=request, scope="feedback_submit", max_requests=10, window_seconds=60.0)
    fb = Feedback(
        user_id=current_user.id,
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

    email_notified = False
    if fb.citizen_email:
        text_body, html_body = render_feedback_confirmation_email(
            citizen_name=fb.citizen_name,
            subject=fb.subject,
            category=fb.category,
            feedback_id=str(fb.id),
        )
        delivery = await send_email(
            to_email=fb.citizen_email,
            subject=f"JAN NIDHI — Feedback Received ({fb.subject[:48]})",
            body_text=text_body,
            body_html=html_body,
        )
        email_notified = bool(delivery.get("sent"))

    return {
        "id": str(fb.id),
        "status": fb.status,
        "subject": fb.subject,
        "created_at": fb.created_at.isoformat(),
        "email_notified": email_notified,
    }


@router.get("/mine")
def get_my_feedback(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return only feedback submissions owned by the authenticated citizen."""
    items = list(
        db.scalars(
            select(Feedback)
            .where(Feedback.user_id == current_user.id)
            .order_by(Feedback.created_at.desc())
            .limit(50)
        ).all()
    )
    return [
        {
            "id": str(f.id),
            "category": f.category,
            "project_id": str(f.project_id) if f.project_id else None,
            "subject": f.subject,
            "message": f.message,
            "status": f.status,
            "admin_response": f.admin_response,
            "created_at": f.created_at.isoformat(),
        }
        for f in items
    ]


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
