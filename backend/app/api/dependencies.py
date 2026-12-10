from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import PermissionCode, has_permission
from app.core.security import decode_token
from app.database.connection import get_db
from app.models import AuditLog, RevokedToken, User

bearer_scheme = HTTPBearer(auto_error=False)


def _validate_access_payload(payload: dict | None, db: Session) -> User | None:
    if not payload or payload.get("type") != "access":
        return None
    jti = payload.get("jti")
    if jti and db.scalar(select(RevokedToken).where(RevokedToken.jti == str(jti))):
        return None
    try:
        user_id = UUID(str(payload.get("sub")))
    except ValueError:
        return None
    user = db.get(User, user_id)
    if not user or not user.is_active:
        return None
    token_ver = payload.get("tv")
    if token_ver is not None and int(token_ver) != int(getattr(user, "token_version", 0)):
        return None
    return user


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication credentials required")
    payload = decode_token(credentials.credentials)
    if not payload or payload.get("type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired access token")
    user = _validate_access_payload(payload, db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session revoked, expired, or inactive")
    return user


def get_optional_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User | None:
    """Return authenticated User when a valid Bearer token is provided, else None."""
    if not credentials:
        return None
    payload = decode_token(credentials.credentials)
    return _validate_access_payload(payload, db)


def require_permission(permission: PermissionCode):
    def _checker(user: User = Depends(get_current_user)) -> User:
        role_code = user.role.code if user.role else ""
        if not has_permission(role_code, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions: requires {permission.value}",
            )
        return user

    return _checker


def record_audit_log(
    db: Session,
    *,
    actor: User | None,
    action: str,
    resource_type: str,
    resource_id: str | None = None,
    before_state: dict | None = None,
    after_state: dict | None = None,
    request: Request | None = None,
    actor_email: str | None = None,
) -> None:
    """Persist an immutable audit log entry for administrative and security actions."""
    xff = request.headers.get("x-forwarded-for") if request else None
    ip_addr = (
        xff.split(",")[0].strip()
        if xff
        else (request.client.host if (request and request.client) else None)
    )
    db.add(
        AuditLog(
            actor_id=actor.id if actor else None,
            actor_email=actor.email if actor else actor_email,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            before_state=before_state,
            after_state=after_state,
            ip_address=ip_addr,
        )
    )
