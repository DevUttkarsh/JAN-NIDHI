import secrets
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies import record_audit_log, require_permission
from app.core.permissions import PermissionCode
from app.core.security import hash_password, mask_aadhaar
from app.database.connection import get_db
from app.models import Permission, Role, User
from app.schemas.admin import AdminUserCreateRequest, AdminUserRoleUpdateRequest
from app.services.email_service import send_email
from app.services.email_templates import render_notification_email

router = APIRouter(prefix="/users", tags=["Users & RBAC"])


@router.get("")
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PermissionCode.MANAGE_USERS)),
):
    users = list(db.scalars(select(User).order_by(User.created_at.desc())).all())
    return [
        {
            "id": str(u.id),
            "email": u.email,
            "phone_number": u.phone_number,
            "full_name": u.full_name,
            "dob": u.dob,
            "aadhaar_number": mask_aadhaar(u.aadhaar_number),
            "photo_data": u.photo_data,
            "state_name": u.state_name,
            "district_name": u.district_name,
            "block_name": u.block_name,
            "city_municipality": u.city_municipality,
            "village_panchayat": u.village_panchayat,
            "ward_number": u.ward_number,
            "preferred_language": u.preferred_language,
            "role": u.role.code if u.role else None,
            "role_name": u.role.name if u.role else None,
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat(),
        }
        for u in users
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: AdminUserCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.MANAGE_USERS)),
):
    email_norm = payload.email.strip().lower()
    if db.scalar(select(User).where(func.lower(User.email) == email_norm)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")
    role = db.scalar(select(Role).where(Role.code == payload.role_code))
    if not role:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role code")

    temp_password = (payload.password or "").strip() or f"JN-{secrets.token_hex(4).upper()}!"

    user = User(
        email=email_norm,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(temp_password),
        role_id=role.id,
        is_active=True,
        must_change_password=True,
    )
    db.add(user)
    db.flush()
    record_audit_log(
        db,
        actor=actor,
        action="create_user",
        resource_type="user",
        resource_id=str(user.id),
        after_state={"email": user.email, "role": role.code},
        request=request,
    )
    db.commit()

    body_text, body_html = render_notification_email(
        badge="Account Created",
        title="Your JAN NIDHI Temporary Password",
        subtitle=f"An administrator has created your JAN NIDHI account ({role.name}).",
        message="Use the temporary password below to sign in. You will be asked to set your own password immediately after your first login.",
        details={
            "Login Email": user.email,
            "Assigned Role": role.name,
            "Temporary Password": temp_password,
            "Portal": "/#/login",
        },
    )
    delivery = await send_email(
        to_email=user.email,
        subject="JAN NIDHI — Your Temporary Login Password",
        body_text=body_text,
        body_html=body_html,
    )

    return {
        "id": str(user.id),
        "email": user.email,
        "role": role.code,
        "must_change_password": True,
        "email_sent": bool(delivery.get("sent")),
    }


@router.patch("/{user_id}/role")
def update_user_role(
    user_id: UUID,
    payload: AdminUserRoleUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_permission(PermissionCode.MANAGE_ROLES)),
):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    role = db.scalar(select(Role).where(Role.code == payload.role_code))
    if not role:
        raise HTTPException(status_code=400, detail="Invalid role_code")

    before = {"role": user.role.code if user.role else None, "is_active": user.is_active}
    user.role_id = role.id
    if payload.is_active is not None:
        user.is_active = payload.is_active
    record_audit_log(
        db,
        actor=actor,
        action="update_user_role",
        resource_type="user",
        resource_id=str(user.id),
        before_state=before,
        after_state={"role": role.code, "is_active": user.is_active},
        request=request,
    )
    db.commit()
    return {"id": str(user.id), "role": role.code, "is_active": user.is_active}


@router.get("/roles")
def list_roles_and_permissions(
    db: Session = Depends(get_db),
    _: User = Depends(require_permission(PermissionCode.MANAGE_ROLES)),
):
    roles = list(db.scalars(select(Role)).all())
    perms = list(db.scalars(select(Permission)).all())
    return {
        "roles": [{"id": str(r.id), "code": r.code, "name": r.name, "description": r.description} for r in roles],
        "permissions": [{"id": str(p.id), "code": p.code, "description": p.description} for p in perms],
    }
